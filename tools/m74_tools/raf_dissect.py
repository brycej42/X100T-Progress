# SPDX-License-Identifier: GPL-2.0-or-later
"""M74: independent RAF dissector and region comparison (X100T_M74_RAW_INTEGRITY.md).

Parses the RAF container (magic, header offsets at 84..108: embedded JPEG, CFA header directory, CFA payload), the CFA
header directory (u32 count, then u16 tag, u16 size, data; big endian) and the embedded JPEG's APP1 (EXIF) segment, and
checks the payload length against the recorded raw dimensions. Compares two RAFs region by region and reports where any
difference lies. Never writes to the RAF files.
Usage: python reports/m74_tools/raf_dissect.py OUT.json A.RAF B.RAF"""
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np


def sha(b):
    return hashlib.sha256(b).hexdigest()


def jpeg_segments(j):
    """(marker, offset, length) of the JPEG's segments up to SOS, and the entropy-coded remainder."""
    out, i = [], 2
    while i + 4 <= len(j) and j[i] == 0xFF:
        m = j[i + 1]
        n = struct.unpack('>H', j[i + 2:i + 4])[0]
        out.append((m, i, n + 2))
        i += 2 + n
        if m == 0xDA:
            break
    return out, i


def parse(path):
    b = Path(path).read_bytes()
    assert b[:16] == b'FUJIFILMCCD-RAW ', 'not a RAF'
    jo, jl, ho, hl, co, cl = struct.unpack('>6I', b[84:108])
    r = dict(path=str(path), size=len(b), magic=b[:16].decode(), format=b[16:20].decode('latin1'),
             camera=b[28:60].split(b'\0')[0].decode('latin1'), version=b[60:64].decode('latin1'),
             regions=dict(header=(0, 84 + 24), jpeg=(jo, jl), cfa_header=(ho, hl), cfa=(co, cl)))
    covered = sorted([(0, 108), (jo, jo + jl), (ho, ho + hl), (co, co + cl)])
    gaps, end = [], 0
    for s, e in covered:
        if s > end:
            gaps.append((end, s))
        end = max(end, e)
    if end < len(b):
        gaps.append((end, len(b)))
    r['gaps'] = gaps
    n = struct.unpack('>I', b[ho:ho + 4])[0]
    i, tags = ho + 4, {}
    for _ in range(n):
        t, s = struct.unpack('>HH', b[i:i + 4])
        tags[t] = b[i + 4:i + 4 + s]
        i += 4 + s
    r['cfa_tags'] = {f'0x{t:04x}': v.hex() if len(v) <= 32 else f'{len(v)} bytes sha {sha(v)[:16]}' for t, v in tags.items()}
    dims = tags.get(0x100)
    if dims and len(dims) == 4:
        h, w = struct.unpack('>HH', dims)
        r['raw_dims'] = (h, w)
        r['payload_check'] = dict(samples=cl // 2, h_x_w=h * w, equal=cl // 2 == h * w, trailing_samples=cl // 2 - h * w)
    j = b[jo:jo + jl]
    segs, sos_end = jpeg_segments(j)
    r['jpeg_segments'] = [(f'{m:02x}', o, n, sha(j[o:o + n])[:16]) for m, o, n in segs]
    r['jpeg_entropy_sha'] = sha(j[sos_end:])
    return b, r


def compare(a, b):
    ba, ra = parse(a)
    bb, rb = parse(b)
    out = dict(a=ra, b=rb, file_equal=ba == bb, regions={})
    for name in ('header', 'jpeg', 'cfa_header', 'cfa'):
        (oa, la), (ob, lb) = ra['regions'][name], rb['regions'][name]
        xa, xb = ba[oa:oa + la], bb[ob:ob + lb]
        d = dict(len_a=la, len_b=lb, equal=xa == xb, sha_a=sha(xa)[:16], sha_b=sha(xb)[:16])
        if name != 'cfa' and xa != xb and la == lb:
            idx = [k for k in range(la) if xa[k] != xb[k]]
            d['differing_bytes'] = len(idx)
            d['first_offsets'] = idx[:16]
        out['regions'][name] = d
    out['gaps_equal'] = [ba[s:e] == bb[s:e] for s, e in ra['gaps']] if ra['gaps'] == rb['gaps'] else 'gap layout differs'
    sa = np.frombuffer(ba[ra['regions']['cfa'][0]:sum(ra['regions']['cfa'])], dtype='<u2').astype(np.int32)
    sb = np.frombuffer(bb[rb['regions']['cfa'][0]:sum(rb['regions']['cfa'])], dtype='<u2').astype(np.int32)
    if len(sa) == len(sb):
        h, w = ra.get('raw_dims', (0, 0))
        dif = sa - sb
        nz = np.flatnonzero(dif)
        c = dict(samples=len(sa), differing=int(len(nz)), share=round(len(nz) / len(sa), 5),
                 max_abs=int(np.abs(dif).max()), mean_a=round(float(sa.mean()), 4), mean_b=round(float(sb.mean()), 4),
                 signed_mean=round(float(dif.mean()), 6))
        tail = dif[h * w:] if h * w <= len(sa) else dif[:0]
        c['trailing_differing'] = int(np.count_nonzero(tail))
        nz = nz[nz < h * w]
        c['differing_in_image'] = int(len(nz))
        if len(nz) and h * w <= len(sa):
            rows, cols = nz // w, nz % w
            c['row_range'] = (int(rows.min()), int(rows.max()))
            c['col_range'] = (int(cols.min()), int(cols.max()))
            c['rows_touched'] = int(len(np.unique(rows)))
            c['phase_6x6'] = np.bincount((rows % 6) * 6 + cols % 6, minlength=36).tolist()
            v = np.abs(dif[nz])
            c['abs_hist'] = {str(k): int(x) for k, x in zip(*np.unique(np.minimum(v, 64), return_counts=True))}
            lvl = sa[nz]
            c['level_of_differing'] = dict(p5=float(np.percentile(lvl, 5)), p50=float(np.percentile(lvl, 50)),
                                           p95=float(np.percentile(lvl, 95)))
            c['level_all'] = dict(p5=float(np.percentile(sa, 5)), p50=float(np.percentile(sa, 50)),
                                  p95=float(np.percentile(sa, 95)), max=int(sa.max()))
            band = np.bincount(rows // max(1, h // 16), minlength=16).tolist()
            c['rows_by_sixteenth'] = band
        out['cfa_samples'] = c
    return out


if __name__ == '__main__':
    res = compare(sys.argv[2], sys.argv[3])
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: res[k] for k in ('file_equal', 'regions', 'gaps_equal')}, default=str))
    print(json.dumps(res.get('cfa_samples'), default=str))
    print(res['a'].get('raw_dims'), res['a'].get('payload_check'), res['a']['camera'], res['a']['gaps'])
