# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track D (X100T_M83_SMOOTH_SKIN_PORTRAITS.md): procedural portrait fixtures for SMOOTH SKIN, made here from
numbers alone (seeded noise and geometry; no photograph, no person, nothing downloaded), so their provenance and license
are this project's. Each plane is the still seam's packed Y0 Y1 Cb Cr layout (M81 skin_runs), 4896 x 3264, injected with
--host-plane; the developed L 3:2 FINE JPEG maps 1:1 onto it.

Layout: six faces in a 3 x 2 grid, one per skin tone (light to deep), each with
  cheek      skin texture (pores: blurred noise sd 6) at the tone's luma and chroma
  eyes       sclera, iris and pupil (fine detail inside skin)
  hair       dark 1-2 px strands above the face (high-frequency, low luma)
  clothing   woven check in a saturated color under the face
  object     a skin-colored wood object beside the face (same chroma, grain texture)
  edge       the face's hard silhouette against the background
Planes: neutral 0 EV, warm 0 EV, cool 0 EV, neutral -1 EV, neutral +1 EV (illumination shifts chroma, exposure scales
luma about black).

    python reports/m83_tools/portraits.py planes            # writes reports/m83-prov/portraits/plane-*.bin, layout.json
    python reports/m83_tools/portraits.py runs [--workers N] # m83-pt-<plane>-<level>, native SMOOTH SKIN choice
    (IMAGE QUALITY FINE first: after SHOOTING 6 the menu reopens there, where FILMROW is not reachable; the first batch
    in that order is kept in m59-experimental/m83/attempts/pt-order-1)
    python reports/m83_tools/portraits.py measure           # reports/m83-prov/portraits/measure.json"""
import argparse
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, PROV  # noqa: E402  (installs the write guard)

sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
OUT = PROV / 'portraits'
WIDTH, HEIGHT, PITCH = 4896, 3264, 9888
# (luma, Cb, Cr) of six skin tones, light to deep (BT.601 full range values typical of skin reflectances)
TONES = ((205, 116, 146), (180, 112, 150), (155, 110, 154), (125, 112, 152), (95, 116, 148), (65, 120, 142))
PLANES = {'neutral': (0, 0, 1.0), 'warm': (-6, 8, 1.0), 'cool': (8, -6, 1.0), 'under': (0, 0, 0.5), 'over': (0, 0, 1.6)}
LEVELS = (('off', 0), ('weak', 1), ('strong', 2))
CELL_W, CELL_H = WIDTH // 3, HEIGHT // 2


def blur(n):
    return (n + np.roll(n, 1, 0) + np.roll(n, 1, 1) + np.roll(np.roll(n, 1, 0), 1, 1)) / 4.0


def regions(i):
    """Region boxes (row0, row1, col0, col1) of face i in plane coordinates, for the measurements."""
    r, c = divmod(i, 3)
    y0, x0 = r * CELL_H, c * CELL_W
    cy, cx = y0 + CELL_H // 2, x0 + CELL_W // 2 - 120
    return dict(cheek=(cy + 40, cy + 200, cx - 330, cx - 130), eye=(cy - 150, cy - 90, cx - 180, cx - 60),
                hair=(y0 + 120, y0 + 260, cx - 300, cx + 300), clothing=(y0 + CELL_H - 230, y0 + CELL_H - 80, cx - 400, cx + 400),
                object=(cy - 200, cy + 200, x0 + CELL_W - 330, x0 + CELL_W - 90),
                background=(y0 + 60, y0 + 200, x0 + 40, x0 + 200), edge=(cy - 40, cy + 40, cx - 470, cx - 410),
                center=(cy, cx))


def plane(name):
    dcb, dcr, gain = PLANES[name]
    rng = np.random.default_rng(83)
    y = np.empty((HEIGHT, WIDTH)); cb = np.full((HEIGHT, WIDTH), 128.0); cr = np.full((HEIGHT, WIDTH), 128.0)
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH]
    y[:] = 150 + 30 * np.sin(xx / 700.0) + 6 * blur(rng.normal(0, 1, (HEIGHT, WIDTH)))     # soft textured background
    for i, (ly, lcb, lcr) in enumerate(TONES):
        b = regions(i)
        cy, cx = b['center']
        face = ((yy - cy) / 430.0) ** 2 + ((xx - cx) / 340.0) ** 2 <= 1.0
        light = 1.0 + 0.12 * (cx - xx) / 340.0                                                 # side light
        pores = 6.0 * blur(blur(rng.normal(0, 1, (HEIGHT, WIDTH))))
        y[face] = (ly * light + pores)[face]
        cb[face], cr[face] = lcb, lcr
        for ex in (cx - 120, cx + 120):                                                        # eyes
            sclera = ((yy - (cy - 120)) / 30.0) ** 2 + ((xx - ex) / 60.0) ** 2 <= 1.0
            iris = ((yy - (cy - 120)) ** 2 + (xx - ex) ** 2) <= 24 ** 2
            pupil = ((yy - (cy - 120)) ** 2 + (xx - ex) ** 2) <= 10 ** 2
            y[sclera], cb[sclera], cr[sclera] = 225, 128, 128
            y[iris], cb[iris], cr[iris] = 90, 140, 120
            y[pupil] = 20
        hair = (yy >= b['hair'][0] - 40) & (yy < cy - 330) & (np.abs(xx - cx) < 360)
        strands = np.where((xx + (yy // 7)) % 5 < 2, 22.0, 60.0)
        y[hair], cb[hair], cr[hair] = strands[hair], 126, 132
        r0, r1, c0, c1 = b['clothing']
        cloth = (yy >= r0 - 40) & (yy < r1 + 40) & (xx >= c0 - 40) & (xx < c1 + 40)
        weave = np.where(((xx // 3) + (yy // 3)) % 2, 70.0, 110.0)
        y[cloth], cb[cloth], cr[cloth] = weave[cloth], 160, 100
        r0, r1, c0, c1 = b['object']
        obj = (yy >= r0) & (yy < r1) & (xx >= c0) & (xx < c1)
        grain = ly + 18 * np.sin(yy / 3.0 + 2 * np.sin(xx / 40.0))
        y[obj], cb[obj], cr[obj] = grain[obj], lcb, lcr
    y = y * gain
    cb, cr = cb + dcb, cr + dcr
    rows = np.zeros((HEIGHT, PITCH), np.uint8)
    packed = rows[:, :WIDTH * 2].reshape(HEIGHT, WIDTH // 2, 4)
    yq = np.clip(np.rint(y), 0, 255).astype(np.uint8)
    packed[:, :, 0], packed[:, :, 1] = yq[:, 0::2], yq[:, 1::2]
    packed[:, :, 2] = np.clip(np.rint((cb[:, 0::2] + cb[:, 1::2]) / 2), 0, 255).astype(np.uint8)
    packed[:, :, 3] = np.clip(np.rint((cr[:, 0::2] + cr[:, 1::2]) / 2), 0, 255).astype(np.uint8)
    return rows.tobytes()


def planes():
    OUT.mkdir(parents=True, exist_ok=True)
    layout = dict(width=WIDTH, height=HEIGHT, pitch=PITCH, tones=TONES, planes=PLANES, faces={}, files={},
                  provenance='procedural (reports/m83_tools/portraits.py, numpy default_rng(83)); no photograph, no person')
    for i in range(len(TONES)):
        layout['faces'][i] = regions(i)
    for name in PLANES:
        path = OUT / f'plane-{name}.bin'
        if not path.exists():
            path.write_bytes(plane(name))
        layout['files'][name] = dict(path=str(path), bytes=path.stat().st_size,
                                     sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        print(name, layout['files'][name]['sha256'][:12], flush=True)
    (OUT / 'layout.json').write_text(json.dumps(layout, indent=1) + '\n')


def jobs():
    from m47_tools.runs import run as _run  # noqa: F401
    from m79_tools.vignette_runs import media, quality
    from x100t_dev.custom_run import CREATIVE_ROW_NO_LIBRARY, smooth_skin, text
    out = []
    for name in PLANES:
        for level, value in LEVELS:
            out.append((f'm83-pt-{name}-{level}', (*media(), '--host-plane', OUT / f'plane-{name}.bin', '--drive',
                                                     text(quality(0) + smooth_skin(value, CREATIVE_ROW_NO_LIBRARY)))))
    return out


def ycc(path):
    from PIL import Image
    im = Image.open(path)
    im.draft('YCbCr', None)
    return np.asarray(im.convert('YCbCr')).astype(np.float64)


def box(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    a = np.apply_along_axis(lambda m: np.convolve(m, k, mode='same'), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode='same'), 1, a)


def measure():
    layout = json.loads((OUT / 'layout.json').read_text())
    runs = DEV / 'reports/custom-run'
    result = {}
    for name in PLANES:
        imgs = {}
        for level, _ in LEVELS:
            jpg = runs / f'm83-pt-{name}-{level}' / 'DSCF0001.JPG'
            if jpg.exists():
                imgs[level] = ycc(jpg)
        if 'off' not in imgs:
            continue
        rows = {}
        for i, b in layout['faces'].items():
            face = {}
            for region in ('cheek', 'eye', 'hair', 'clothing', 'object', 'background'):
                r0, r1, c0, c1 = b[region]
                per = {}
                for level, im in imgs.items():
                    y = im[r0:r1, c0:c1, 0]
                    hp = y - box(y, 4)
                    per[level] = dict(texture_sd=round(float(hp[8:-8, 8:-8].std()), 3), mean_y=round(float(y.mean()), 2),
                                      mean_cb=round(float(im[r0:r1, c0:c1, 1].mean()), 2),
                                      mean_cr=round(float(im[r0:r1, c0:c1, 2].mean()), 2))
                face[region] = per
            r0, r1, c0, c1 = b['edge']
            face['edge'] = {level: round(float(im[r0:r1, c0:c0 + 20, 0].mean() - im[r0:r1, c1 - 20:c1, 0].mean()), 2)
                            for level, im in imgs.items()}
            rows[i] = face
        result[name] = rows
    (OUT / 'measure.json').write_text(json.dumps(result, indent=1) + '\n')
    for name, rows in result.items():
        for i, face in rows.items():
            def ratio(region, level):
                off = face[region]['off']['texture_sd']
                return round(face[region].get(level, {}).get('texture_sd', float('nan')) / off, 3) if off else None
            print(name, i, 'cheek', ratio('cheek', 'weak'), ratio('cheek', 'strong'), 'hair', ratio('hair', 'strong'),
                  'cloth', ratio('clothing', 'strong'), 'object', ratio('object', 'strong'), 'eye', ratio('eye', 'strong'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    if args.stage == 'planes':
        planes()
    elif args.stage == 'runs':
        from m47_tools.runs import run
        with ThreadPoolExecutor(args.workers) as pool:
            for name, code in pool.map(run, jobs()):
                print(name, code, flush=True)
    elif args.stage == 'measure':
        measure()


if __name__ == '__main__':
    main()
