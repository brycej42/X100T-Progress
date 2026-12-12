# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: decode the probe build's encoder-input records (mod/x100t_shape.c x100t_shape_probe) from a run's report.json,
with the saved JPEGs' frame sizes. Read only.
    python reports/m75_tools/probe.py RUN_DIR [RUN_DIR...]"""
import json
import struct
import sys
from pathlib import Path

IN = ('width', 'unknown_04', 'height', 'data', 'capacity', 'size', 'alignment', 'mode', 'flags', 'first', 'second')
PK = ('mode', 'shift', 'scale_x', 'scale_y', 'source_address', 'source_half_stride', 'source_width', 'source_height',
      'source_max_x', 'source_max_y', 'destination_address', 'destination_half_stride', 'margin_x', 'margin_y',
      'destination_width', 'destination_height', 'destination_max_x', 'destination_max_y', 'distortion', 'completion')
HEAD = ('site', 'kind', 'scale', 'order', 'flags', 'encode_kind', 'initialize', 'primary_at', 'secondary_at', 'thumbnail_at')
WORDS = 10 + 11 + 2 * 31


def jpeg_size(path):
    b = Path(path).read_bytes()
    i = 2
    while i < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', b[i + 5:i + 9])
            return w, h
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return None


def records(raw):
    w = struct.unpack('<%dI' % (len(raw) // 4), raw)
    calls = w[0]
    out = []
    for k in range(max(0, calls - 4), calls):
        r = w[4 + (k & 3) * WORDS:4 + (k & 3 + 1) * WORDS] if False else w[4 + (k & 3) * WORDS:4 + ((k & 3) + 1) * WORDS]
        rec = {n: r[i] for i, n in enumerate(HEAD)}
        rec['call'] = k
        rec['thumbnail'] = dict(zip(IN, r[10:21]))
        rec['primary'] = dict(zip(IN, r[21:32]))
        rec['primary_packet'] = dict(zip(PK, r[32:52]))
        rec['secondary'] = dict(zip(IN, r[52:63]))
        rec['secondary_packet'] = dict(zip(PK, r[63:83]))
        out.append(rec)
    return calls, out


def fmt(d):
    return ' '.join(f'{k}={v:#x}' if v > 4096 else f'{k}={v}' for k, v in d.items())


def main():
    for run in sys.argv[1:]:
        run = Path(run)
        rep = json.loads((run / 'report.json').read_text())
        jpegs = sorted(run.rglob('*.JPG'))
        print('==', run.name, [(p.name, jpeg_size(p)) for p in jpegs])
        peeks = [p for p in rep.get('peeks', []) if int(p['address'], 16) and len(p['bytes']) >= 2 * 4 * (4 + WORDS)]
        if not peeks:
            continue
        calls, recs = records(bytes.fromhex(peeks[-1]['bytes']))
        print('calls', calls)
        for rec in recs:
            print(' call %d site %#x kind %d scale %d order %d flags %#x encode_kind %d init %d ptrs %#x %#x %#x' % (
                rec['call'], rec['site'], rec['kind'], rec['scale'], rec['order'], rec['flags'], rec['encode_kind'],
                rec['initialize'], rec['primary_at'], rec['secondary_at'], rec['thumbnail_at']))
            for part in ('thumbnail', 'primary', 'primary_packet', 'secondary', 'secondary_packet'):
                print('   %-16s %s' % (part, fmt(rec[part])))


if __name__ == '__main__':
    main()
