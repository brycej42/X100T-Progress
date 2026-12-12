# SPDX-License-Identifier: GPL-2.0-or-later
"""M69 Track D: a camera-side still scene and the high-shutter model (X100T_M69_STILL_SCENE.md, X100T_M69_SHUTTER_MODEL.md).
Experimental emulator only, through experimental/m63_loader/run.py --sensor-scene: the scene BMP replaces the EXR II
capture sensor's external RGB input (the catalog's 1x1 gray stand-in) before exposure and readout, so stock's own
exposure, readout, development and JPEG path process it. Nothing is inserted after readout. No camera.

    python reports/m69_tools/still_scene.py steps QUAL_DIR      # writes NAME-steps/-stage/-args.txt and gray128.bmp
    python reports/m69_tools/still_scene.py check QUAL_DIR OUT.json

Measured per run: EXIF (ExposureTime, FNumber, ISO, program), JPEG mean luminance and clipping, and for chart runs the
scene's structure in the JPEG: the correlation between the scene's luma, resampled to the JPEG frame, and the JPEG's
luma, and the 18 film_scene patch means (band 2) as luma."""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m68_tools.exposure import exif, luminance  # noqa: E402

SHOT = ['SHOT', 'R:100', 'SAVE']


def M(speed, f=8):
    return [f'S:shutter_speed_dial:{speed}', f'S:aperture_ring:{f}']


CHART, GRAY = 'film-scene.bmp', 'gray128.bmp'
# name: (stage, scene or None, settings)
RUNS = {
    'm69-s-ref': ('A', None, M(125)),
    'm69-s-gray': ('A', GRAY, M(125)),
    'm69-s-chart': ('A', CHART, M(125)),
    'm69-s-chart-p': ('A', CHART, []),                       # program AE on the chart
    'm69-s-chart-g': ('G', CHART, M(125)),                   # with the M67 plan (mod) loaded
    'm69-s-chart-250': ('A', CHART, M(250)),
    'm69-s-chart-500': ('A', CHART, M(500)),
    'm69-s-chart-1000': ('A', CHART, M(1000)),
    'm69-s-chart-2000': ('A', CHART, M(2000)),
    'm69-s-gray-1000': ('A', GRAY, M(1000)),
    'm69-s-gray-2000': ('A', GRAY, M(2000)),
}


def write_bmp(path, width, height, rgb):
    stride = (width * 3 + 3) & ~3
    body = bytearray()
    for y in range(height - 1, -1, -1):
        row = bytearray()
        for x in range(width):
            r, g, b = rgb(x, y)
            row += bytes((b, g, r))
        body += row + b'\0' * (stride - len(row))
    header = b'BM' + struct.pack('<IHHI', 54 + len(body), 0, 0, 54)
    info = struct.pack('<IiiHHIIiiII', 40, width, height, 1, 24, 0, len(body), 2835, 2835, 0, 0)
    Path(path).write_bytes(header + info + body)


def write_steps(qual):
    write_bmp(qual / GRAY, 720, 480, lambda x, y: (128, 128, 128))
    for name, (stage, scene, settings) in RUNS.items():
        (qual / f'{name}-stage.txt').write_text(stage + '\n')
        (qual / f'{name}-args.txt').write_text((f'--sensor-scene m60/qual69s/{scene}' if scene else '') + '\n')
        (qual / f'{name}-steps.txt').write_text(' '.join(['R:100'] + settings + ['R:100'] + SHOT) + '\n')
    (qual / 'still-runs.txt').write_text('\n'.join(RUNS) + '\n')


def structure(jpg, scene):
    import numpy as np
    from PIL import Image
    y = np.asarray(Image.open(jpg).convert('L'), dtype=np.float64)
    s = Image.open(scene).convert('L').resize((y.shape[1], y.shape[0]), Image.BILINEAR)
    s = np.asarray(s, dtype=np.float64)
    corr = float(np.corrcoef(y.ravel(), s.ravel())[0, 1]) if y.std() > 0 and s.std() > 0 else None
    h, w = y.shape
    band = (2 * h // 5, 3 * h // 5)                          # film_scene band 2: the 18 patches
    cells = []
    for i in range(18):
        x0, x1 = i * w // 18, (i + 1) * w // 18
        cy0, cy1 = band[0] + (band[1] - band[0]) // 4, band[1] - (band[1] - band[0]) // 4
        cx0, cx1 = x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4
        cells.append(round(float(y[cy0:cy1, cx0:cx1].mean()), 2))
    return dict(correlation=None if corr is None else round(corr, 4), patch_luma=cells,
                row_std=round(float(y.mean(axis=1).std()), 3), col_std=round(float(y.mean(axis=0).std()), 3))


def check(qual, out):
    result = {}
    for name in (qual / 'still-runs.txt').read_text().split():
        p = qual / name / 'report.json'
        if not p.exists():
            result[name] = dict(missing=True)
            continue
        r = json.loads(p.read_text())
        jpgs = sorted((qual / name).glob('save*/DSCF*.JPG'))
        res = dict(error=r.get('error'), stage=r.get('stage'), sensor_scene=r.get('sensor_scene'),
                   files=[j.name for j in jpgs])
        if jpgs:
            res.update(exif=exif(jpgs[-1]), luminance=luminance(jpgs[-1]))
            scene = RUNS[name][1]
            res['structure'] = structure(jpgs[-1], qual / (scene or GRAY))
            import hashlib
            res['jpeg_sha256'] = hashlib.sha256(jpgs[-1].read_bytes()).hexdigest()
        result[name] = res
    Path(out).write_text(json.dumps(result, indent=1))
    for k, v in result.items():
        print(k, v.get('error'), v.get('exif'), v.get('luminance'), (v.get('structure') or {}).get('correlation'))


if __name__ == '__main__':
    if sys.argv[1] == 'steps':
        write_steps(Path(sys.argv[2]))
    else:
        check(Path(sys.argv[2]), sys.argv[3])
