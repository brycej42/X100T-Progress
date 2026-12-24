# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 10 (X100T_M86_PLAYBACK_ICONS.md): the playback screens' film icon for every film, on the experimental runner.

One card holds the same developed picture once per film, so two screens differ only in the photo's own words and its icon.
Stock films and ETERNA are the camera's conversions of the M68 RAF (m86-cv-film-NN); the other added films and the
refused cases are ETERNA's file with only the MakerNote FilmMode value replaced (0xf100 + n is what the mod writes:
x100t_film_processing.c film_metadata), which is stated wherever they are reported.

    python reports/m86_tools/icon_runs.py write      cards and jobs m86-ic-stock, -off (default plan), -on (icons plan)
                                                     and m86-ic-info-*, the information screen of every photo
    python reports/m86_tools/icon_runs.py sheet      reports/m86-prov/icons/*.png: icon crops by photo, screen and run"""
import io
import json
import shutil
import struct
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools.conv_runs import PICTURE, Q, SCENES, X  # noqa: E402

CARD = PROV / 'icons/card'
STOCK = ('PROVIA', 'VELVIA', 'ASTIA', 'CLASSIC CHROME', 'PRO NEG HI', 'PRO NEG STD', 'MONOCHROME', 'MONOCHROME+Ye',
         'MONOCHROME+R', 'MONOCHROME+G', 'SEPIA')          # picker rows 0-10, checked against the tags below
TAGS = {0: 0x000, 1: 0x200, 2: 0x120, 3: 0x600, 4: 0x501, 5: 0x500}
ADDED = {14: 0xf100, 15: 0xf101, 16: 0xf102, 17: 0xf103, 18: 0xf104, 20: 0xf106, 21: 0xf107, 22: 0xf108, 23: 0xf109}
OTHER = {'card slot 1, loaded': 0xf10a, 'card slot 2, empty': 0xf10b, 'unknown private tag': 0xf1ff, 'later Fujifilm tag': 0xb00}
RIGHT, DISP = 'P:selector.right::4', 'P:disp_back_button'


def film_entry(data):
    start = data.find(b'FUJIFILM\x0c\x00\x00\x00')
    for index in range(struct.unpack_from('<H', data, start + 12)[0]):
        at = start + 14 + index * 12
        if struct.unpack_from('<H', data, at)[0] == 0x1401:
            return at + 8
    return None


def small(data):
    """The photo with its picture recompressed (the card's size limit in the emulator) and its Exif segment, MakerNote and
    thumbnail byte for byte."""
    assert data[:4] == b'\xff\xd8\xff\xe1'
    end = 4 + struct.unpack('>H', data[4:6])[0]
    out = io.BytesIO()
    Image.open(io.BytesIO(data)).save(out, 'JPEG', quality=70, subsampling='4:2:2')
    body = out.getvalue()
    skip = 4 + struct.unpack('>H', body[4:6])[0] if body[2:4] == b'\xff\xe0' else 2
    return data[:end] + body[skip:]


def cards():
    CARD.mkdir(parents=True, exist_ok=True)
    source = lambda row: (Q / f'm86-cv-film-{row:02d}/save0/DSCF0002.JPG').read_bytes()
    photos = []
    for row, name in enumerate(STOCK):
        data = source(row)
        at = film_entry(data)
        tag = struct.unpack_from('<H', data, at)[0] if at else None
        if tag != TAGS.get(row):
            raise SystemExit(f'{name}: FilmMode {tag} is not the expected {TAGS.get(row)}')
        photos.append((name, data, 'converted'))
    eterna = source(11)
    at = film_entry(eterna)
    for label, tag in [*((f'film {v}', t) for v, t in ADDED.items()), *OTHER.items()]:
        data = bytearray(eterna)
        struct.pack_into('<H', data, at, tag)
        photos.append((label, bytes(data), 'converted' if tag == 0xf100 else 'FilmMode replaced'))
    rows = []
    for number, (label, data, origin) in enumerate(photos, 1):
        (CARD / f'DSCF{number:04d}.JPG').write_bytes(small(data))
        rows.append(dict(number=number, film=label, origin=origin))
    (CARD / '200.JSN').write_text(json.dumps(dict(name='Base classic-chrome', base='classic-chrome'), indent=1) + '\n')
    (PROV / 'icons/photos.json').write_text(json.dumps(rows, indent=1) + '\n')
    return rows


def write():
    rows = cards()
    walk = [RIGHT, 'R:40'] * len(rows)
    steps = ['R:100', 'P:playback_button', 'R:100', *walk, DISP, 'R:40', DISP, 'R:40', DISP, 'R:40', *walk]
    args = [f'--card-file DCIM/100_FUJI/DSCF{r["number"]:04d}.JPG={(CARD / f"DSCF{r['number']:04d}.JPG").as_posix()}' for r in rows]
    args.append(f'--card-file FUJIMOD/FILMS/200.JSN={(CARD / "200.JSN").as_posix()}')
    info = ['R:100', 'P:playback_button', 'R:100', DISP, 'R:40', DISP, 'R:60', *walk]   # DISP twice: the information screen
    names = []
    for name, plan in (('m86-ic-info-stock', None), ('m86-ic-info-on', 'm86-prov/plan-m86-icons'),
                       ('m86-ic-stock', None), ('m86-ic-off', 'm84-prov/plan-m84-thumb-pb1'), ('m86-ic-on', 'm86-prov/plan-m86-icons')):
        if (Q / f'{name}-steps.txt').exists():
            print('kept', name)
            continue
        files = dict(stage='G' if plan else 'A', apo='OFF', build='10', limit='3600 900', steps=' '.join(info if 'info' in name else steps), args=' '.join(args))
        if plan:
            files['plan'] = plan
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        shutil.copyfile(PICTURE, SCENES / f'scene-{name}.bmp')
        names.append(name)
    (X / 'm86/ic.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(rows), 'photos;', names)


def compare(left, right):
    """Every screen of two finished runs of the same steps: the changed pixels' box (left, top, right, bottom)."""
    import numpy as np
    from PIL import Image
    from m86_tools.instruments import Unmeasured
    reports = [json.loads((Q / name / 'report.json').read_text()) for name in (left, right)]
    if any(r.get('error') for r in reports) or [s['step'] for s in reports[0]['steps']] != [s['step'] for s in reports[1]['steps']]:
        raise Unmeasured(f'{left} and {right} are not two finished runs of the same steps')
    rows = []
    for index in range(len(reports[0]['steps'])):
        if [bool(r['steps'][index].get('png')) for r in reports] != [True, True]:
            rows.append('no screen' if not any(r['steps'][index].get('png') for r in reports) else 'one screen missing')
            continue
        a, b = (np.asarray(Image.open(Q / name / f's{index:02d}.png').convert('RGB'), int) for name in (left, right))
        ys, xs = np.nonzero((a != b).any(2)) if a.shape == b.shape else ([0], [0])
        rows.append([int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1] if len(xs) else None)
    return rows


def sheet():
    """Standard screen: photo 24 first (step 3), then 1-24 (steps 5, 7, ...); DISP runs show the same order."""
    films = [r['film'] for r in json.loads((PROV / 'icons/photos.json').read_text())]
    order, out = [films[-1], *films], {}
    for left, right in (('m86-ic-stock', 'm86-ic-on'), ('m86-ic-stock', 'm86-ic-off'), ('m86-ic-info-stock', 'm86-ic-info-on')):
        if not all((Q / n / 'report.json').exists() for n in (left, right)):
            print('missing', left, right)
            continue
        rows = compare(left, right)
        first = 7 if 'info' in left else 3
        out[f'{left} / {right}'] = dict(photos=[dict(film=f, step=first + 2 * i, box=rows[first + 2 * i]) for i, f in enumerate(order)], every_step=rows)
        print(left, right, [(f, rows[first + 2 * i]) for i, f in enumerate(order)], 'steps changed', sum(isinstance(r, list) for r in rows), 'of', len(rows))
    (PROV / 'icons/compare.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')


if __name__ == '__main__':
    {'write': write, 'sheet': sheet}[sys.argv[1]]()
