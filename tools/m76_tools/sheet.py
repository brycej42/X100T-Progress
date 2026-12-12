# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: contact sheet of a run's screenshots (labels are the file names). python sheet.py RUN_DIR OUT.png [FIRST LAST] [COLS]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

run, out = Path(sys.argv[1]), sys.argv[2]
shots = sorted(run.glob('s*.png'))
if len(sys.argv) > 4:
    shots = shots[int(sys.argv[3]):int(sys.argv[4]) + 1]
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 4
w, h = Image.open(shots[0]).size
scale = 0.5 if w > 400 else 1.0
tw, th = int(w * scale), int(h * scale)
sheet = Image.new('RGB', (cols * tw, ((len(shots) + cols - 1) // cols) * (th + 14)), 'white')
for i, p in enumerate(shots):
    x, y = (i % cols) * tw, (i // cols) * (th + 14)
    sheet.paste(Image.open(p).convert('RGB').resize((tw, th)), (x, y + 14))
    ImageDraw.Draw(sheet).text((x + 2, y), p.stem, fill='black')
sheet.save(out)
print(len(shots), sheet.size)
