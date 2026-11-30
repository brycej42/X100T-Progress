# SPDX-License-Identifier: GPL-2.0-or-later
"""M47 comparison images (read only): halation SIZE/ULTRA crops and clarity grating crops from the chart runs, and the
menu screenshot sheets. Writes reports/m47-prov/images/."""
from pathlib import Path

from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
R = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m47-prov/images'


def jpg(name):
    return Image.open(sorted((R / name).glob('*.JPG'))[-1]).convert('RGB')


def strip(items, box, scale, path):
    crops = [(label, jpg(run).crop(box)) for label, run in items]
    w, h = crops[0][1].size
    w, h = int(w * scale), int(h * scale)
    sheet = Image.new('RGB', (len(crops) * (w + 8), h + 28), (255, 255, 255))
    for i, (label, image) in enumerate(crops):
        sheet.paste(image.resize((w, h), Image.LANCZOS), (i * (w + 8), 28))
        ImageDraw.Draw(sheet).text((i * (w + 8) + 4, 6), label, fill=(0, 0, 0))
    sheet.save(OUT / path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # The 120 px disc on dark ground (center 1800, 2550) and 500 px to its right.
    strip([('OFF', 'm47-chart-off'), ('STRONG REALISTIC', 'm47-halo-strong-warm-realistic'), ('STRONG MEDIUM', 'm47-halo-strong-warm-medium'),
           ('STRONG LARGE', 'm47-halo-strong-warm-large'), ('ULTRA REALISTIC', 'm47-halo-ultra-warm-realistic'), ('ULTRA LARGE', 'm47-halo-ultra-warm-large')],
          (1580, 2190, 2440, 2890), 0.4, 'halation-size-ultra.png')
    strip([('STRONG NEUTRAL LARGE', 'm47-halo-strong-neutral-large'), ('STRONG RED LARGE', 'm47-halo-strong-red-large'),
           ('STRONG WARM LARGE', 'm47-halo-strong-warm-large')], (1580, 2190, 2440, 2890), 0.4, 'halation-colors-large.png')
    # Gratings of period 16, 32 and 64 px (fourth to sixth sevenths), rows 1700-2100.
    strip([('CLARITY -5', 'm47-clarity-minus5'), ('0', 'm47-clarity-0'), ('+5', 'm47-clarity-plus5')],
          (2100, 1700, 4190, 2100), 0.35, 'clarity-gratings.png')
    strip([('CLARITY -5', 'm47-clarity-minus5'), ('0', 'm47-clarity-0'), ('+5', 'm47-clarity-plus5')],
          (0, 0, 4896, 1100), 0.18, 'clarity-steps-ramp.png')
    for sheet, name in (('ui-sheet.png', 'halation-page-lists.png'), ('clarity-ui-sheet.png', 'clarity-row-list.png'),
                        ('final-persist-b-sheet.png', 'pages-after-cold-boot.png'), ('reset-sheet.png', 'shooting-menu-reset.png'),
                        ('reset-explore3-sheet.png', 'reset-menu.png')):
        Image.open(DEV / 'reports/m47-prov' / sheet).save(OUT / name)
    print(sorted(p.name for p in OUT.iterdir()))


if __name__ == '__main__':
    main()
