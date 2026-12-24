# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track B (X100T_M81_RAF_GEOMETRY.md): read the RAF directory and the tenth record (RAFData, tag 0xC000) of
X100T RAFs, read only. Big-endian RAF header; the metadata directory at the offset in header bytes 92..99.

    python reports/m81_tools/rafdata.py RAF [RAF ...]"""
import json
import struct
import sys


def directory(raf):
    b = open(raf, 'rb').read()
    assert b[:16] == b'FUJIFILMCCD-RAW ', raf
    jpeg_off, jpeg_len, meta_off, meta_len, cfa_off, cfa_len = struct.unpack('>6I', b[84:108])
    meta = b[meta_off:meta_off + meta_len]
    count = struct.unpack('>I', meta[:4])[0]
    cur, recs = 4, []
    for _ in range(count):
        tag, length = struct.unpack('>HH', meta[cur:cur + 4])
        recs.append((tag, cur + 4, length))
        cur += 4 + length
    return dict(b=b, meta=meta, recs=recs, jpeg=(jpeg_off, jpeg_len), meta_span=(meta_off, meta_len),
                cfa=(cfa_off, cfa_len), used=cur)


def rafdata(raf):
    d = directory(raf)
    tag, off, length = d['recs'][-1]
    assert tag == 0xc000, hex(tag)
    return d, d['meta'][off:off + length]


def le32(data, offset):
    return struct.unpack_from('<I', data, offset)[0]


def summary(raf):
    d, data = rafdata(raf)
    return dict(raf=raf, records=len(d['recs']), tags=['%#06x:%d' % (t, n) for t, _, n in d['recs']],
                meta_len=d['meta_span'][1], used=d['used'], rafdata_len=len(data), header=data[:4].hex(),
                sensor=[le32(data, 4 + 4 * i) for i in range(3)],
                pairs=[(le32(data, 0x10 + 8 * i), le32(data, 0x14 + 8 * i)) for i in range(7)],
                code_d4=data[0xd4], jpeg_hw=(le32(data, 0x1388), le32(data, 0x138c)))


if __name__ == '__main__':
    for r in sys.argv[1:]:
        print(json.dumps(summary(r)))
