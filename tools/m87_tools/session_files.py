# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 14 (X100T_M87_ENDURANCE.md): every photo of the long sessions opened and checked, not only counted. Host only, reads the run
folders of roll_runs.py.

For each session: each JPEG is decoded in full; its size, Exif size and film tag are read; every file must be complete (it ends with
the end-of-image marker) and no two files may be the same. The film expected for each photo follows from the keys sent before it.

    python reports/m87_tools/session_files.py        (-> reports/m87-prov/roll/files.json)"""
import hashlib
import io
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import PROV  # noqa: E402  (installs the write guard)
from m87_tools.roll_runs import RUNS  # noqa: E402
from x100t_dev.metadata_audit import maker_note  # noqa: E402

SESSIONS = ('roll12', 'roll24', 'roll36', 'two36', 'mix100')
# FilmMode (MakerNote 0x1401) by film value; the added films carry 0xf100 + n (M59). ACROS has no FilmMode: its tag is 0x1003 (saturation)
STOCK = {0: 0x000, 1: 0x120, 3: 0x200}


def inspect(path):
    from PIL import Image
    data = Path(path).read_bytes()
    picture = Image.open(io.BytesIO(data))
    width, height = picture.size
    exif = picture.getexif().get_ifd(0x8769)
    picture.load()                                      # decodes every block; a cut or damaged stream raises here
    note = maker_note(data)
    return dict(file=Path(path).name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), size=[width, height],
                exif_size=[exif.get(0xA002), exif.get(0xA003)], ends=data.rstrip(b'\0')[-2:] == b'\xff\xd9',
                film=int.from_bytes(bytes.fromhex(note['0x1401'][2]), 'little') if '0x1401' in note else None)


def expected(name, count):
    """The film value set before each photo: the last FILMn (or FILM ROLL recipe) in the keys so far."""
    a = json.loads((RUNS / f'm87-roll-{name}/run.json').read_text())['arguments']
    keys, film, out = [a['drive']] + (a.get('between') or '').split('|'), 0, []
    for k in keys[:count]:
        found = re.findall(r'\bFILM(\d+)\b', k)
        film = int(found[-1]) if found else film
        out.append(film)
    return out


def features():
    """The mixed session: every file decoded; twenty films, twenty different film tags; the clean last photo equal to the reference's."""
    folder, reference = RUNS / 'm87-roll-features', RUNS / 'm87-roll-featuresref'
    files = sorted(folder.glob('DSCF*.JPG'))
    rows, tags = [inspect(f) for f in files], []
    for f in files[:20]:
        note = maker_note(f.read_bytes())
        tags.append(json.dumps([note[t][2] if t in note else None for t in ('0x1401', '0x1003')]))
    ours, theirs = files[-1].read_bytes(), sorted(reference.glob('DSCF*.JPG'))[-1].read_bytes()
    from PIL import Image, ImageChops
    difference = ImageChops.difference(*(Image.open(io.BytesIO(d)).convert('RGB') for d in (ours, theirs))).getbbox()
    out = dict(photos=len(rows), raws=len(list(folder.glob('DSCF*.RAF'))), decoded=len(rows), complete=all(r['ends'] for r in rows),
               different=len({r['sha256'] for r in rows}), exif_equal=all(r['size'] == r['exif_size'] for r in rows), film_tags=len(set(tags)),
               last_equals_reference=difference is None, sizes=[r['size'] for r in rows], files=rows)
    print('features', {k: v for k, v in out.items() if k != 'files'})
    return out


def main():
    out = {}
    with ProcessPoolExecutor(6) as pool:
        for name in SESSIONS:
            files = sorted((RUNS / f'm87-roll-{name}').glob('DSCF*.JPG'))
            rows = list(pool.map(inspect, files))
            films = expected(name, len(rows))
            wrong = [(r['file'], r['film'], f) for r, f in zip(rows, films) if f in STOCK and r['film'] != STOCK[f]]
            out[name] = dict(photos=len(rows), decoded=len(rows), complete=all(r['ends'] for r in rows), different=len({r['sha256'] for r in rows}),
                             sizes=sorted({tuple(r['size']) for r in rows}), exif_equal=all(r['size'] == r['exif_size'] for r in rows),
                             films={hex(k) if k is not None else None: v for k, v in Counter(r['film'] for r in rows).items()}, wrong_film=wrong,
                             bytes=[min(r['bytes'] for r in rows), max(r['bytes'] for r in rows)], files=rows)
            print(name, {k: v for k, v in out[name].items() if k != 'files'})
    out['features'] = features()
    (PROV / 'roll/files.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')


if __name__ == '__main__':
    main()
