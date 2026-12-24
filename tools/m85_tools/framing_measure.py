# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 B-15 (X100T_M85_FRAMING.md): what the presented frame shows against what the saved JPEG holds, for each shot of
a framing run (reports/m85_tools/framing_runs.py). Passive: reads the run's files only.

For each SHOW followed by a shot (the screenshot taken just before the BURST), pairs drive-N-panel.png (the composed
panel, what the user sees) and drive-N-main.png (the main video plane, the whole live-view field) with the next JPEG:

  visible    the video rectangle the panel presents: rows / columns where the panel is not blanked to black (the chart
             never goes below 24), and the scanout metadata's main-plane clip rectangle;
  jpeg       where the saved JPEG's field lies in the live-view field: the JPEG decoded, reduced and aligned to the
             main plane by normalized cross-correlation over scale, aspect and offset;
  metrics    horizontal / vertical coverage (visible extent inside the JPEG field over the JPEG field's extent, and
             JPEG field inside the visible area over the visible extent), center offset (pixels), pixel aspect
             (JPEG field x scale over y scale), crop-boundary error per edge (visible edge minus JPEG field edge,
             display pixels) and the chart ticks the JPEG shows at its edges (framing_chart's crop lines).

    python reports/m85_tools/framing_measure.py RUN [RUN ...]   (writes reports/m85-prov/framing/measure-RUN.json)"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m85_tools import framing_chart  # noqa: E402

RUNS = DEV / 'reports/custom-run'
# the 3:2 width of each IMAGE SIZE (a JPEG of any aspect is a centered crop of its size's 3:2 field)
LARGE_3_2_WIDTH = {'L': 4896, 'M': 3456, 'S': 2496}
HEIGHT_3_2 = {'L': 3264, 'M': 2304, 'S': 1664}


def size_of(dims):
    w, h = dims
    for name in ('L', 'M', 'S'):
        if (w == LARGE_3_2_WIDTH[name] and h <= HEIGHT_3_2[name]) or (h == HEIGHT_3_2[name] and w <= LARGE_3_2_WIDTH[name]):
            return name
    raise ValueError(f'no IMAGE SIZE holds {dims}')


def luma(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def visible(panel, main):
    """The presented video rectangle: rows and columns of the panel that are not blanked (blanked: at least 97 % of
    the row or column below luma 6; the chart's darkest pixels are 24 and stock's OSD draws over blanked areas)."""
    p = luma(panel)
    dark = p < 6
    rows = np.where(dark.mean(1) < 0.97)[0]
    cols = np.where(dark.mean(0) < 0.97)[0]
    if not len(rows) or not len(cols):
        return None
    return [int(cols[0]), int(rows[0]), int(cols[-1] - cols[0] + 1), int(rows[-1] - rows[0] + 1)]


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d else 0.0


def align(jpeg, main, full_width):
    """The JPEG field's rectangle in main-plane pixels (x, y, w, h) and the best correlation. full_width: an L 3:2
    JPEG's width at the given JPEG's reduction (it spans the whole live-view field)."""
    mh, mw = main.shape
    jw, jh = jpeg.size
    best = (-2, None)
    base = mw / full_width
    for scale in np.arange(0.97, 1.0301, 0.005):
        for aspect in (0.99, 1.0, 1.01):
            w, h = jw * base * scale, jh * base * scale * aspect
            tw, th = int(round(w)), int(round(h))
            if tw > mw + 2 or th > mh + 2 or tw < 16 or th < 16:
                continue
            t = luma(np.asarray(jpeg.resize((tw, th), Image.BILINEAR), np.float64))
            cx, cy = (mw - tw) / 2, (mh - th) / 2
            for dy in range(-8, 9, 2):
                for dx in range(-8, 9, 2):
                    x, y = int(round(cx + dx)), int(round(cy + dy))
                    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + tw, mw), min(y + th, mh)
                    if x1 - x0 < 16 or y1 - y0 < 16:
                        continue
                    score = ncc(main[y0:y1, x0:x1], t[y0 - y:y1 - y, x0 - x:x1 - x])
                    if score > best[0]:
                        best = (score, (x, y, w, h, scale, aspect))
    score, (x, y, w, h, scale, aspect) = best
    # refine the offset to one pixel around the best
    t = luma(np.asarray(jpeg.resize((int(round(w)), int(round(h))), Image.BILINEAR), np.float64))
    th, tw = t.shape
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            xx, yy = x + dx, y + dy
            x0, y0, x1, y1 = max(xx, 0), max(yy, 0), min(xx + tw, mw), min(yy + th, mh)
            s = ncc(main[y0:y1, x0:x1], t[y0 - yy:y1 - yy, x0 - xx:x1 - xx])
            if s > score:
                score, best = s, (s, (xx, yy, w, h, scale, aspect))
    _, (x, y, w, h, scale, aspect) = best
    return dict(rect=[x, y, round(w, 2), round(h, 2)], scale=round(float(scale), 4), pixel_aspect=round(1 / aspect, 4),
                correlation=round(score, 4))


def ticks(jpeg):
    """Chart tick colors found within 2 % of the JPEG's edges (which crop lines it shows)."""
    a = np.asarray(jpeg.resize((jpeg.size[0] // 8, jpeg.size[1] // 8), Image.BILINEAR), np.int32)
    h, w, _ = a.shape
    band = max(2, int(0.02 * max(h, w)))
    found = {}
    for ratio, color in framing_chart.TICK_COLORS.items():
        near = (np.abs(a - np.array(color)).sum(2) < 90)
        found[ratio] = dict(top=bool(near[:band].any()), bottom=bool(near[-band:].any()),
                            left=bool(near[:, :band].any()), right=bool(near[:, -band:].any()))
    return {k: v for k, v in found.items() if any(v.values())}


def measure(run):
    out = RUNS / run
    report = json.loads((out / 'run.json').read_text())
    drive = report['arguments'] if isinstance(report['arguments'], dict) else dict(report['arguments'])
    tokens = drive.get('drive', '').split()
    jpegs = sorted(out.glob('DSCF*.JPG'))
    shows = sorted(int(m.group(1)) for p in out.glob('drive-*-panel.png') if (m := re.match(r'drive-(\d+)-panel', p.name)))
    shot_shows = [i for i in shows if i + 1 < len(tokens) and tokens[i + 1].startswith('BURST')]
    rows = []
    for k, (index, jpeg_path) in enumerate(zip(shot_shows, jpegs)):
        panel = np.asarray(Image.open(out / f'drive-{index:02d}-panel.png').convert('RGB'), np.float64)
        main = np.asarray(Image.open(out / f'drive-{index:02d}-main.png').convert('RGB'), np.float64)
        scan = json.loads((out / f'scanout-drive-{index:02d}.json').read_text()) if (out / f'scanout-drive-{index:02d}.json').exists() else {}
        clip = ((scan.get('main') or {}).get('clip_rectangle')) or ((scan.get('panel') or {}).get('main') or {}).get('clip_rectangle')
        jpeg = Image.open(jpeg_path).convert('RGB')
        vis = visible(panel, main)
        reduction = 4
        small = jpeg.resize((jpeg.size[0] // reduction, jpeg.size[1] // reduction), Image.BILINEAR)
        fit = align(small, luma(main), LARGE_3_2_WIDTH[size_of(jpeg.size)] / reduction) if vis else None
        row = dict(show=index, jpeg=jpeg_path.name, jpeg_size=list(jpeg.size), visible=vis, clip=clip, jpeg_field=fit,
                   ticks=ticks(jpeg))
        if vis and fit:
            vx, vy, vw, vh = vis
            fx, fy, fw, fh = fit['rect']
            ox = max(0, min(vx + vw, fx + fw) - max(vx, fx))
            oy = max(0, min(vy + vh, fy + fh) - max(vy, fy))
            row['metrics'] = dict(
                horizontal_coverage_of_jpeg=round(ox / fw, 4), vertical_coverage_of_jpeg=round(oy / fh, 4),
                jpeg_share_of_visible_horizontal=round(ox / vw, 4), jpeg_share_of_visible_vertical=round(oy / vh, 4),
                center_offset=[round(vx + vw / 2 - (fx + fw / 2), 2), round(vy + vh / 2 - (fy + fh / 2), 2)],
                edge_error=dict(left=round(vx - fx, 2), top=round(vy - fy, 2), right=round(vx + vw - fx - fw, 2),
                                bottom=round(vy + vh - fy - fh, 2)),
                visible_aspect=round(vw / vh, 4), jpeg_aspect=round(jpeg.size[0] / jpeg.size[1], 4))
        rows.append(row)
    target = PROV / 'framing' / f'measure-{run}.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(dict(run=run, shots=rows, peek=report.get('peek')), indent=1, default=str).encode() + b'\n')
    for r in rows:
        m = r.get('metrics') or {}
        print(run, r['show'], r['jpeg'], r['jpeg_size'], 'visible', r['visible'], 'clip', r['clip'],
              'field', (r['jpeg_field'] or {}).get('rect'), 'corr', (r['jpeg_field'] or {}).get('correlation'),
              'edges', m.get('edge_error'), flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        measure(name)
