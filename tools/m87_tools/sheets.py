# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 22: comparison sheets from finished runs, every picture the emulator's own. reports/m87-prov/sheets/*.png."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import PROV  # noqa: E402  (installs the write guard)
from m87_tools.bracket_runs import RUNS  # noqa: E402
from m87_tools.phone_runs import source  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

Q = Path(__file__).resolve().parents[5] / 'm59-experimental/m60/qual80'
OUT = PROV / 'sheets'
FONT = ImageFont.load_default(18)


def sheet(name, cells, columns, box=(480, 320)):
    """cells: (caption, path or Image or None); fitted into the box, never stretched."""
    w, h = box[0] + 8, box[1] + 34
    page = Image.new('RGB', (w * columns, h * -(-len(cells) // columns)), (32, 32, 32))
    draw = ImageDraw.Draw(page)
    for i, (caption, source) in enumerate(cells):
        x, y = i % columns * w + 4, i // columns * h + 4
        draw.text((x + 2, y), caption, fill=(255, 255, 255), font=FONT)
        if source is not None:
            image = source if isinstance(source, Image.Image) else Image.open(source).convert('RGB')
            image.thumbnail(box, Image.LANCZOS)
            page.paste(image, (x + (box[0] - image.width) // 2, y + 26))
    OUT.mkdir(exist_ok=True)
    page.save(OUT / f'{name}.png')
    print(name, len(cells), page.size)


def last(n):
    return sorted((Q / n).rglob('DSCF*.JPG'))[-1]


def main():
    shots = lambda n: sorted((RUNS / n).glob('DSCF*.JPG'))
    a, b = shots('m87-cb-all'), shots('m87-cb-allref')
    sheet('bracket', [(f'Bracket, one press: C{i + 1}', a[i]) for i in range(3)] + [(f'Single shot on C{i + 1}: no pixel differs', b[i]) for i in range(3)], 3)
    films = json.loads((PROV / 'conversion/films.json').read_text())['films']
    sheet('films', [(f'Film {r["film"]}: equal to M86', last(f'm87-cv-film-{r["film"]:02}')) for r in films], 5, (380, 254))
    sheet('raw-vignette', [(f'RAW CONVERSION, VIGNETTE {s.upper()}', last(f'm87-cv-{s}')) for s in ('off', 'weak', 'medium', 'strong')], 4)
    matrix = json.loads((PROV / 'framing/matrix.json').read_text())['6524']
    styles = (('off', 'OFF'), ('black', 'BLACK'), ('line', 'LINE'), ('semi', 'SEMI-TRANSPARENT'))
    sheet('framing', [(f'65:24, {t}: {where}', Q / f'm87-fr-{s}-6524' / matrix[s]['shown'][k]) for k, where in
                      (('lcd', 'rear screen'), ('evf', 'electronic finder'), ('playback', 'playback')) for s, t in styles], 4)
    sheet('phone', [(f'{t}: {w}', get(k)) for w, get in
                    (('photo', lambda k: source(f'l{k}')), ('phone copy before M87', lambda k: Q / f'm87-ph-before-l{k}/phone-1-1.JPG'),
                     ('phone copy now', lambda k: Q / f'm87-ph-after-l{k}/phone-1-1.JPG')) for t, k in (('65:24', '6524'), ('2.35:1', '235'), ('5:4', '54'), ('7:6', '76'))], 4)
    r = json.loads((Q / 'm87-fr-roll-6524/report.json').read_text())
    pictures = [s['png'] for s in r['steps'] if s.get('png')]
    page = lambda n, i: RUNS / f'm87-roll-{n}/page-{i:02}-panel.png'
    lcd = next(p for p in reversed(pictures) if Image.open(Q / 'm87-fr-roll-6524' / p).width == 720)
    evf = next(p for p in reversed(pictures) if Image.open(Q / 'm87-fr-roll-6524' / p).width == 1024)
    sheet('film-roll', [('Roll loaded', page('roll12', 0)), ('After six photos', page('roll12', 6)), ('After twelve', page('roll12', 12)),
                        ('Frame counter, rear screen', Q / 'm87-fr-roll-6524' / lcd), ('Frame counter, electronic finder', Q / 'm87-fr-roll-6524' / evf),
                        ('Power cut after two photos, cold start', page('resume', 0))], 3)


if __name__ == '__main__':
    main()
