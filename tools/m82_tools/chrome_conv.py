# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track E (X100T_M82_CHROME_MEMORY.md): M68's Color Chrome RAW CONVERSION workflows (m68-r-off, -chrome-weak,
-chrome-strong: the scene RAF of m52-c-raw-l32 developed AS SHOT) rerun unchanged on the M82 default image
(reports/m82-prov/plan-m82), plus SMOOTH SKIN STRONG in the same conversion, which must leave status 6 and the
pixels of the plain conversion. Runner: m59-experimental/m60/qual82c (M68's run-one.sh and scene, plan-m82).

    python reports/m82_tools/chrome_conv.py steps QUAL_DIR
    python reports/m82_tools/chrome_conv.py check QUAL_DIR OUT.json"""
import json
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m68_tools import conv_runs  # noqa: E402

M68 = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual68c')
SKIN_REPORT = '0x5e1ae8'      # x100t_fx_skin in plan-m82 (checked against plan.json by check)
CASES = {'off': {}, 'chrome-weak': {4: 1}, 'chrome-strong': {4: 2}, 'skin-strong': {23: 2}, 'chrome-skin': {4: 2, 23: 2}}


def fxsets(values):
    """M66's format 3 record with values_count 24 (this build), so value 23 is read back as written."""
    b = bytearray(512)
    struct.pack_into('<8I', b, 0, 0x54535846, 3, 1, 512, 8, 52, 24, 0)
    struct.pack_into('<I', b, 32 + 52 * 7, 1)
    for index, value in values.items():
        b[36 + 52 * 7 + index] = value
    struct.pack_into('<I', b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def write_steps(qual):
    names = []
    for case, values in CASES.items():
        name = f'm82-cc-{case}'
        source = M68 / f'm68-r-{case if case.startswith(("off", "chrome-w", "chrome-s")) and case != "chrome-skin" else "off"}'
        steps = (M68 / f'{source.name}-steps.txt').read_text()
        (qual / f'{name}-steps.txt').write_text(steps.replace('UNTILJPG:2:900', f'UNTILJPG:2:900 PEEK:{SKIN_REPORT}:0x10'))
        fx = qual / f'{name}-FXSETS.BIN'
        fx.write_bytes(fxsets(values))
        args = (M68 / f'{source.name}-args.txt').read_text().split()
        args[1] = f'FUJIMOD/FXSETS.BIN={fx.as_posix()}'
        (qual / f'{name}-args.txt').write_text(' '.join(args) + '\n')
        names.append(name)
    (qual / 'conv-runs.txt').write_text('\n'.join(names) + '\n')
    print(len(names), 'runs')


def jpeg(qual, name):
    files = sorted((qual / name).glob('save*/DCIM/100_FUJI/DSCF0002.JPG')) or sorted((qual / name).rglob('DSCF0002.JPG'))
    return files[-1] if files else None


def check(qual, out):
    from PIL import Image
    import numpy as np
    pixels = lambda p: np.asarray(Image.open(p).convert('RGB'), np.int16) if p else None
    symbols = json.loads((Path(__file__).resolve().parents[1] / 'm82-prov/plan-m82/plan.json').read_text())['symbols']
    assert hex(symbols['x100t_fx_skin']) == SKIN_REPORT
    result = {}
    for case in CASES:
        name = f'm82-cc-{case}'
        row = conv_runs.summary(qual, name)
        mine = jpeg(qual, name)
        base = jpeg(M68, f'm68-r-{case}') if case in ('off', 'chrome-weak', 'chrome-strong') else None
        report = json.loads((qual / name / 'report.json').read_text()) if (qual / name / 'report.json').exists() else {}
        skin = [x for x in report.get('peeks', []) if x['address'] == '0x5e1ae8']
        row.update(jpeg=str(mine), m68=str(base))
        if mine is not None and base is not None:
            a, b = pixels(mine), pixels(base)
            row['m68_pixels_equal'] = bool(a.shape == b.shape and (a == b).all())
        if skin:
            row['skin_report'] = struct.unpack('<4I', bytes.fromhex(skin[-1]['bytes']))
        result[name] = row
    off = pixels(jpeg(qual, 'm82-cc-off'))
    for case, other in (('skin-strong', 'm82-cc-off'), ('chrome-skin', 'm82-cc-chrome-strong')):
        a, b = pixels(jpeg(qual, f'm82-cc-{case}')), pixels(jpeg(qual, other))
        result[f'm82-cc-{case}'][f'pixels_equal_{other}'] = bool(a is not None and b is not None and a.shape == b.shape and (a == b).all())
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(result, indent=1, default=str))
    for k, v in result.items():
        print(k, json.dumps(v, default=str)[:400])


if __name__ == '__main__':
    if sys.argv[1] == 'steps':
        write_steps(Path(sys.argv[2]))
    else:
        check(Path(sys.argv[2]), sys.argv[3])
