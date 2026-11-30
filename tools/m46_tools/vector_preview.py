# SPDX-License-Identifier: GPL-2.0-or-later
"""Approximate host preview of a GVFF vector (even-odd fill, flattened cubics). Inspection only."""
from PIL import Image, ImageChops, ImageDraw


def subpaths(path):
    c, out, cur = list(path.coordinates), [], None
    i = 0
    for s in path.segments:
        if s == 2:
            cur = [(c[i], c[i + 1])]; out.append(cur); i += 2
        elif s == 4:
            cur.append((c[i], c[i + 1])); i += 2
        elif s == 12:
            p0 = cur[-1]; p1, p2, p3 = (c[i], c[i + 1]), (c[i + 2], c[i + 3]), (c[i + 4], c[i + 5]); i += 6
            for k in range(1, 9):
                t = k / 8
                cur.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * d + t ** 3 * e
                                 for a, b, d, e in zip(p0, p1, p2, p3)))
    return out


def render(g, scale=4, background=(50, 50, 50)):
    x0, y0, x1, y1 = g.bounds
    w, h = round(abs(x1 - x0) * scale), round(abs(y1 - y0) * scale)
    img = Image.new('RGB', (w, h), background)
    for p in g.paths:
        if not p.flags & 2:
            continue
        mask = Image.new('1', (w, h), 0)
        for sp in subpaths(p):
            one = Image.new('1', (w, h), 0)
            pts = [((x - min(x0, x1)) * scale, (max(y0, y1) - y) * scale) for x, y in sp]
            if len(pts) > 2:
                ImageDraw.Draw(one).polygon(pts, fill=1)
            mask = ImageChops.logical_xor(mask, one)
        r, gg, b, a = g.paints[p.words[4]].parameters[:4]
        img.paste(tuple(round(v * 255) for v in (r, gg, b)), mask=mask)
    return img
