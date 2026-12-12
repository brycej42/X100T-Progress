# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: the Q menu's IMAGE SIZE tile (pixels 190-420 x 150-240 of a 720x480 panel) from every screenshot of a run, as
one sheet. python reports/m76_tools/q_tiles.py RUN_DIR OUT.png [FIRST LAST]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

run, out = Path(sys.argv[1]), sys.argv[2]
shots = sorted(run.glob('s*.png'))
if len(sys.argv) > 4:
    shots = shots[int(sys.argv[3]):int(sys.argv[4]) + 1]
cols, w, h = 6, 230, 90
sheet = Image.new('RGB', (cols * w, ((len(shots) + cols - 1) // cols) * (h + 12)), 'white')
for i, p in enumerate(shots):
    x, y = (i % cols) * w, (i // cols) * (h + 12)
    sheet.paste(Image.open(p).convert('RGB').crop((190, 150, 420, 240)), (x, y + 12))
    ImageDraw.Draw(sheet).text((x + 2, y), p.stem, fill='black')
sheet.save(out)
