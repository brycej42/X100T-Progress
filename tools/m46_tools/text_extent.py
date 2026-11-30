# SPDX-License-Identifier: GPL-2.0-or-later
"""Horizontal extent of text in a panel band (read only, M46).

Usage: python text_extent.py PANEL.png Y0 Y1 X0 X1 [--min LUMA]
Prints the first and last columns in [X0, X1) whose pixels in rows [Y0, Y1) are brighter than the band's background
by the threshold, and the width between them. Panels are the emulator's 720 x 480 display, so columns are screen x.
"""
import argparse
import json

from PIL import Image


def extent(path, y0, y1, x0, x1, minimum=60):
    image = Image.open(path).convert('L')
    pixels = image.load()
    columns = []
    for x in range(x0, x1):
        values = [pixels[x, y] for y in range(y0, y1)]
        columns.append(max(values) - min(values))
    lit = [x0 + i for i, c in enumerate(columns) if c >= minimum]
    if not lit:
        return None
    return dict(left=lit[0], right=lit[-1] + 1, width=lit[-1] + 1 - lit[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('panel')
    parser.add_argument('box', type=int, nargs=4)
    parser.add_argument('--min', type=int, default=60)
    args = parser.parse_args()
    y0, y1, x0, x1 = args.box
    print(json.dumps(extent(args.panel, y0, y1, x0, x1, args.min)))


def runs(path, y0, y1, x0, x1, minimum=60, gap=14):
    """Text runs in the band: lit column spans separated by more than `gap` dark columns."""
    image = Image.open(path).convert('L')
    pixels = image.load()
    lit = [x for x in range(x0, x1) if max(pixels[x, y] for y in range(y0, y1)) - min(pixels[x, y] for y in range(y0, y1)) >= minimum]
    out = []
    for x in lit:
        if out and x - out[-1][1] <= gap:
            out[-1][1] = x + 1
        else:
            out.append([x, x + 1])
    return [dict(left=a, right=b, width=b - a) for a, b in out]
