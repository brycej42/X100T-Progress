# SPDX-License-Identifier: GPL-2.0-or-later
"""Host preview: FujiMod's golden-spiral geometry over a captured X100T LCD frame.

SIMULATED. Pillow composites the guide on the host. No code runs in the firmware,
and no control or setting state exists. The optical viewfinder is not covered.
"""
import argparse
import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

from .stock_image import ROOT


def icons():
    path = ROOT / 'decomp/mods/lib/framing/icons.py'
    spec = importlib.util.spec_from_file_location('framing_icons', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def spiral_points(width, height, rotation=0, mirror=False):
    guide = icons().golden_spiral_guide(width, height, rotation, mirror)
    stroke = next(path for path in guide.paths if path.flags == 1)
    values = stroke.coordinates
    return list(zip(values[::2], values[1::2]))


def compose(source, output):
    image = Image.open(source).convert('RGB')
    points = spiral_points(*image.size)
    span_x = max(x for x, _ in points) or 1
    span_y = max(y for _, y in points) or 1
    scaled = [(x * (image.width - 1) / span_x, y * (image.height - 1) / span_y) for x, y in points]
    ImageDraw.Draw(image).line(scaled, fill=(255, 220, 0), width=2)
    image.save(output)
    return scaled


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(len(compose(args.source, args.output)), 'points')


if __name__ == '__main__':
    main()
