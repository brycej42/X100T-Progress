# SPDX-License-Identifier: GPL-2.0-or-later
"""Contact sheet of drive panels: python sheet.py RUN_DIR OUT.png"""
import glob, sys
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + '/drive-*-panel.png'))
ims = [Image.open(f).convert('RGB').resize((360, 240)) for f in fs]
cols = 4; rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (cols * 364, rows * 258), (255, 255, 255))
for k, (f, i) in enumerate(zip(fs, ims)):
    x, y = (k % cols) * 364, (k // cols) * 258
    s.paste(i, (x, y + 16)); ImageDraw.Draw(s).text((x + 2, y + 2), f[-17:], fill=(0, 0, 0))
s.save(sys.argv[2]); print(len(fs))
