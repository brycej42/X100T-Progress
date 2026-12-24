# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 5 (X100T_M87_CUSTOM_SETTINGS_BKT.md): CUSTOM SETTINGS BKT set up on its own page and shot, against single shots of the
same custom settings, approved runner, native keys only, one unchanging scene, every M87 option in the image.

Setup, the same in every job of a group (each step changes the live settings, then EDIT/SAVE CUSTOM SETTING stores them):
  C1 ASTIA, COLOR, grain                    C2 Velvia, SHARPNESS, NOISE REDUCTION, Color Chrome and FX Blue
  C3 added film 14, tones, grain, chrome    C4 film 20 with halation          C5 film 11, no effect
  C6 film 13, then a favorite recipe on it  C7 film 15, Color Chrome, FX Blue          live PROVIA, no effect
  all     frames C1 C2 C3, C4 C5 C6, C7 C7 C1 (a repeat), one press each (photos 1-9)
  allref  single shots of the same nine, by SELECT CUSTOM SETTING, in the same order (the grain seed follows the photo's number)
  back    frames C3 C2 C1 (reversed), then BRACKET OFF and a single shot, then stock's own FILM SIMULATION BKT from DRIVE (1-7)
  backref singles C3 C2 C1 (its photos 4-7 follow C1's recall, so they are not back's live settings and are not compared)
  liveref the live settings of back, never bracketed: a single shot, then stock's bracket
  raw     FINE+RAW, frames C1 C2 C3, one press           rawref  the same with single shots
  rawlive raw's live settings, one FINE+RAW shot, the bracket never set
  rawstock  stock firmware (--control): FINE+RAW, then FILM SIMULATION BKT from DRIVE, one press; its DRIVE list shown
  rawon   the mod: the bracket ON first, FINE+RAW chosen afterward, the page shown, one press
  keep    BRACKET ON, C3 C1 C2, stock power-off          kept    the same card and NAND powered on again, one press
  keptref keep's card powered on, DRIVE single, SELECT C3 C1 C2, a single each
  full    a full card, one press                         fullstock  stock's bracket on a full card
  fullprobe  the menu rows of a card with no recipes
  missing a card whose C2 favorite names a recipe file that is not there: frames C2 C2 C2 (identical), then C2 C7 C4, C7 and C4
          never saved on this body    missingref  the same six with single shots

    python reports/m87_tools/bracket_runs.py run JOB [JOB ...] [--workers N]     python reports/m87_tools/bracket_runs.py summary"""
import hashlib
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m87_tools.probe import launch  # noqa: E402

sys.path.insert(0, str(DEV / 'src'))
from x100t_dev.custom_run import OK, choose, effects, save, select, tab, text  # noqa: E402
from x100t_dev.rec_film import FILM_ROW  # noqa: E402

RUNS = DEV / 'reports/custom-run'
CARD = 'reports/m79-prov/vignette/cards/vignette.json'
FLAGS = ['--native', '--cache', '2', '--seed', '305441741', '--strength', 'off', '--size', 'small', '--film-scene', '1', '--face-empty',
         '--card-budget', '400000']
FRESH = ['--media', 'reports/custom-run/build7', '--recipe-card', CARD]
OPTIONS = {f'X100T_{n}': '1' for n in ('PHONE_COPY', 'CUSTOM_BKT', 'FAVORITE_GUARD', 'SLOT_NAMES', 'RAW_VIGNETTE', 'OZ_COLD', 'FILM_ROLL', 'FRAMING_STYLE')}
MENU2 = lambda row, moves: f'OPEN LEFT ROW1 RIGHT ROW{7 + row} EXE_M {moves} EXE_M EXIT WAIT1'
# DRIVE opens on the current row
drive = lambda row: 'DRIVE WAIT1 ' + 'DOWN ' * row + 'EXE_M WAIT1'
BACK_TO_STILL = 'DRIVE WAIT1 UP UP UP UP EXE_M WAIT1'
# roughness, size, halation strength, color, Color Chrome, FX Blue
THREE = ' '.join(['FILM1', MENU2(1, 'UP UP'), text(effects((2, 1, 0, 0, 0, 0))), text(save(1)), 'WAIT2',
                  'FILM3', MENU2(2, 'UP'), MENU2(5, 'DOWN'), text(effects((0, 0, 0, 0, 2, 2))), text(save(2)), 'WAIT2',
                  'FILM14', MENU2(3, 'DOWN DOWN DOWN DOWN'), MENU2(4, 'DOWN DOWN'), text(effects((1, 0, 0, 0, 1, 0))), text(save(3)), 'WAIT2'])
SEVEN = ' '.join([THREE, 'FILM20', text(effects((0, 0, 3, 1, 0, 0))), text(save(4)), 'WAIT2', 'FILM11', text(effects((0,) * 6)), text(save(5)), 'WAIT2',
                  'FILM13', text(save(6)), 'WAIT2', 'FILM15', text(effects((0, 0, 0, 0, 2, 2))), text(save(7)), 'WAIT2',
                  # the library's Rolloff made active, then given to C6 (FAVORITE RECIPES assigns the active recipe)
                  'OPEN LEFT ROW5 RIGHT ROW36 EXE_M ROW1 EXE_M EXIT WAIT1 OPEN LEFT ROW5 RIGHT ROW38 EXE_M ROW5 EXE_M WAIT2 DISP_B EXIT WAIT1'])
LIVE = f'FILM0 {text(effects((0,) * 6))} WAIT1'


def missing_card():
    files = json.loads((DEV / CARD).read_text())
    files['FUJIMOD/SETTINGS.JSN'] = '{\n "recipes": {\n  "c2": "GONE.JSN"\n }\n}\n'
    (PROV / 'bracket').mkdir(exist_ok=True)
    path = PROV / 'bracket/missing-card.json'
    path.write_bytes((json.dumps(files, indent=1) + '\n').encode())
    return str(path)


def page(on, *slots, row=46):
    """CUSTOM SETTINGS BKT: BRACKET, then FRAME 1-3 (1-7). Its row is 40 on a card without recipes (four recipe rows are not shown)."""
    keys = tab(5, row) + [OK] + choose(0, on)
    for n, slot in enumerate(slots, 1):
        keys += choose(n, slot - 1)
    return text(keys + ['DISP_B', 'EXIT']) + ' WAIT1'


pick = lambda slot: text(select(slot)) + ' WAIT1'
# first tab first: the menu reopens on the page left last
RAW = 'OPEN LEFT ROW0 RIGHT FILMROW UP UP EXE_M DOWN DOWN EXE_M EXIT WAIT1'
RAW_ROW = RAW.replace('FILMROW UP UP', f'ROW{FILM_ROW - 2}')       # with a film bracket on, stock grays FILM SIMULATION out and the cursor skips it
S = drive(0)
KEEP = ['--media', 'reports/custom-run/m87-cb-keep']
# job: flags, keys before the first press, keys between presses, seconds after each
JOBS = {
    'all': (FRESH, f'{SEVEN} {LIVE} {S} {page(1, 1, 2, 3)}', [page(1, 4, 5, 6), page(1, 7, 7, 1)], 60),
    'allref': (FRESH, f'{SEVEN} {LIVE} {S} {pick(1)}', [pick(n) for n in (2, 3, 4, 5, 6, 7, 7, 1)], 30),
    'back': (FRESH, f'{THREE} {LIVE} {S} {page(1, 3, 2, 1)}', [page(0), drive(4)], 60),
    'backref': (FRESH, f'{THREE} {LIVE} {S} {pick(3)}', [pick(2), pick(1), LIVE, drive(4)], 60),
    'liveref': (FRESH, f'{THREE} {LIVE} {S}', [drive(4)], 60),
    'raw': (FRESH, f'{THREE} {LIVE} {RAW} {S} {page(1, 1, 2, 3)}', [], 80),
    'rawref': (FRESH, f'{THREE} {LIVE} {RAW} {S} {pick(1)}', [pick(2), pick(3)], 40),
    'rawlive': (FRESH, f'{THREE} {LIVE} {RAW} {S}', [], 80),
    'rawstock': (FRESH[:2] + ['--control'], f'{RAW} DRIVE WAIT1 DOWN DOWN DOWN DOWN SHOW EXE_M WAIT1 SHOW:live', [], 60),
    'rawon': (FRESH, f'{page(1, 1, 2, 3)} {RAW_ROW} OPEN LEFT ROW5 RIGHT ROW46 EXE_M SHOW DISP_B EXIT WAIT1 DRIVE WAIT1 SHOW:drive DISP_B WAIT1 SHOW:live', [], 60),
    'keep': (FRESH + ['--save-media', '--halt'], f'{THREE} {LIVE} {S} {page(1, 3, 1, 2)}', None, 20),
    'kept': (KEEP, 'WAIT1 OPEN LEFT ROW5 RIGHT ROW46 EXE_M SHOW DISP_B EXIT', [], 60),
    'keptref': (KEEP, f'{BACK_TO_STILL} {pick(3)}', [pick(1), pick(2)], 30),
    'full': (FRESH + ['--full-card'], f'{THREE} {LIVE} {S} {page(1, 1, 2, 3, row=40)} SHOW', [], 60),
    'missing': (FRESH[:2] + ['--recipe-card', missing_card()], f'{THREE} {LIVE} {S} {page(1, 2, 2, 2)}', [page(1, 2, 7, 4)], 60),
    'missingref': (FRESH[:2] + ['--recipe-card', missing_card()], f'{THREE} {LIVE} {S} {pick(2)}', ['WAIT1', 'WAIT1', 'WAIT1', pick(7), pick(4)], 30),
    'fullprobe': (FRESH + ['--full-card'], 'OPEN LEFT ROW5 RIGHT ROW38 SHOW ROW41 SHOW ROW42 SHOW ROW43 SHOW EXIT', None, 5),
    'fullstock': (FRESH + ['--full-card'], f'{THREE} {LIVE} {drive(4)}', [], 60),
}
# photo -> reference photo that must have its pixels and its film/setting MakerNote
PAIRS = [(('all', i), ('allref', i)) for i in range(9)] + [(('back', i), ('backref', i)) for i in range(3)] + [(('back', i + 3), ('liveref', i)) for i in range(4)] + \
        [(('raw', 0), ('rawlive', 0))] + [(('kept', i), ('keptref', i)) for i in range(3)] + \
        [(('missing', i), ('missingref', i)) for i in range(6)]


def job(name):
    flags, before, between, after = JOBS[name]
    shots = 0 if between is None else 1 + len(between)
    return name, launch('m87-cb-' + name, FLAGS + flags + ['--shots', str(shots), '--after', str(after), '--drive', f'WAIT1 {before}',
                                                           '--between', '|'.join(between or ['WAIT1'])], OPTIONS)


def files(name, kind='JPG'):
    return sorted((RUNS / f'm87-cb-{name}').glob(f'DSCF*.{kind}'))


def thumbnail(data):
    """The Exif thumbnail's JPEG bytes (the second SOI, inside APP1)."""
    start, end = data.find(b'\xff\xd8', 2), 4 + int.from_bytes(data[4:6], 'big')
    if not 0 < start < end:
        raise ValueError('no thumbnail in APP1')
    return data[start:end]


def thumbnail_matches(paths):
    """For each photo, the photos of the set whose picture its thumbnail is nearest to (3:2 in 160 x 120: rows 7-112 hold the picture)."""
    small = [np.asarray(Image.open(p).convert('RGB').resize((160, 106), Image.BOX), float) for p in paths]
    out = []
    for p in paths:
        t = np.asarray(Image.open(io.BytesIO(thumbnail(p.read_bytes()))).convert('RGB'), float)[7:113]
        d = [round(float(np.abs(t - s).mean()), 3) for s in small]
        out.append([i for i, v in enumerate(d) if v <= min(d) + 0.05])
    return out


def describe(path):
    from x100t_dev.metadata_audit import maker_note
    data = path.read_bytes()
    note, im = maker_note(data), Image.open(path)
    exif = im.getexif().get_ifd(0x8769)
    return dict(file=path.name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), size=im.size,
                exif=[exif.get(0xa002), exif.get(0xa003)], exposure=[str(exif.get(k)) for k in (0x829a, 0x829d, 0x8827)], thumbnail=hashlib.sha256(thumbnail(data)).hexdigest(),
                maker={k: note[k][2] for k in ('0x1001', '0x1002', '0x1003', '0x1004', '0x100e', '0x1040', '0x1041', '0x1400', '0x1401', '0x1403')
                       if k in note})


def summary():
    pixels = lambda p: np.asarray(Image.open(p).convert('RGB'), np.int16)
    out = {}
    for name in JOBS:
        run = RUNS / f'm87-cb-{name}/run.json'
        report = json.loads(run.read_text()) if run.exists() else {}
        out[name] = dict(failure=report.get('failure', 'not run'), jpeg=[describe(p) for p in files(name)],
                         raf=[dict(file=p.name, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files(name, 'RAF')])
        print(name, out[name]['failure'], len(out[name]['jpeg']), 'JPEG', len(out[name]['raf']), 'RAF')

    def compare(pair):
        (a, i), (b, j) = pair
        pa, pb = files(a), files(b)
        if i >= len(pa) or j >= len(pb):
            return dict(a=f'{a} {i + 1}', b=f'{b} {j + 1}', missing=True)
        x, y = pixels(pa[i]), pixels(pb[j])
        same = lambda k: out[a]['jpeg'][i][k] == out[b]['jpeg'][j][k]
        d = np.abs(x - y) if x.shape == y.shape else np.array([[255]])
        return dict(a=f'{a} {i + 1}', b=f'{b} {j + 1}', max=int(d.max()), mean=round(float(d.mean()), 4), maker=same('maker'), exposure=same('exposure'),
                    exif=same('exif'))
    with ThreadPoolExecutor(4) as pool:
        out['compare'] = list(pool.map(compare, PAIRS))
    out['thumbnails'] = {n: thumbnail_matches(files(n)) for n in ('all', 'back', 'kept') if files(n)}
    (PROV / 'bracket').mkdir(exist_ok=True)
    (PROV / 'bracket/summary.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for r in out['compare']:
        print(json.dumps(r))


if __name__ == '__main__':
    if sys.argv[1] == 'summary':
        summary()
    else:
        names, workers = sys.argv[2:], 1
        if '--workers' in names:
            i = names.index('--workers')
            workers, names = int(names[i + 1]), names[:i]
        with ThreadPoolExecutor(workers) as pool:
            for name, code in pool.map(job, names):
                print(name, code, flush=True)
