# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track A Thumb-2 qualification (X100T_M83_THUMB2_QUALIFICATION.md), M82's tool with the two drifted routes
repaired (ROUTES), a configuration (--env) shared by both states and an M83 tag. Replay recorded approved-runner runs from
their recorded arguments twice, as the all-ARM image and as the image with X100T_THUMB, and compare the two.

    python reports/m83_tools/thumb_qual.py run [--workers N] [--thumb "files"] [--tag T] [--env K=V ...] [--only S ...]
    python reports/m83_tools/thumb_qual.py compare OUT.json [--tag T]
    python reports/m83_tools/thumb_qual.py classify OUT.json [--tag T]

Runs m83-<tag>-{arm,thumb}-<source> (tag tq by default). Compared per pair: every output file byte for byte (JPEG, RAF, card and NAND
images, panel screenshots), JPEG pixels separately from JPEG bytes, and run.json's failure, photos, store, state, peek,
pickers, records, passes (instruction counts of the still pass, which is ARM in both) and card tree.
The source runs cover recipe library, save, favorites, UPDATE RECIPE, WB SHIFT recipes, MONOCHROMATIC COLOR, SETTING
CONTROL, recipe apply, settings pages, ULTRAFINE, LIGHT LEAKS, CLARITY reset, recall, VIGNETTE with C1, native RESIZE
(X100T_PLAYBACK=1) and every effect at once with SMOOTH SKIN and the pipeline instrumentation."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV  # noqa: E402  (installs the write guard)
RUNS = DEV / 'reports/custom-run'
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, keys  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m64_tools.update_jobs import LIVE, update  # noqa: E402
from x100t_dev.custom_run import BACK, CREATIVE_ROW_NO_LIBRARY, OK, STAMP_PAGE, tab, text  # noqa: E402

ALL = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
SOURCES = {   # source run: extra environment it was made with
    'm49-lib-acros': {}, 'm50-save-every': {}, 'm50-fav-assign': {}, 'm52-u-picker': {}, 'm53-r-eterna-halt': {},
    'm54-l-expired': {}, 'm55-u-page': {}, 'm56-u-page': {}, 'm57-u-page': {}, 'm58-q-clamp-trace': {},
    'm48-reset-back': {}, 'm47-recall-build': {}, 'm64-u-back': {}, 'm64-w-acros': {}, 'm64-m-acros-off-final-pass1': {},
    'm66-c-page-pass1': {}, 'm67-r-apply': {}, 'm79-v-c1-off': {},
    'm81-rsf-0-l32': {'X100T_PLAYBACK': '1'}, 'm81-rsf-0-l6524': {'X100T_PLAYBACK': '1'},
    'm81-pipe2-every-l32': {'X100T_FX_DEFINES': 'X100T_PIPELINE_MEMORY', 'X100T_SMOOTH_SKIN_LEVEL': '2'},
}
# M83 5.1: the two routes that drifted after they were recorded (X100T_M83_THUMB2_QUALIFICATION.md section 2).
# m57-u-page: CREATIVE EFFECTS > DATE STAMP was row 1 in M57; M58 inserted NEGATIVE at row 1, so DATE STAMP is
#   custom_run.STAMP_PAGE (2). The route is M57's generator with that row: the page, then STAMP/STYLE/FORMAT/CORNER.
# m64-u-back: M64's change() ends with MONOCHROMATIC COLOR +5/-3 on ETERNA (film 14); since M65 that row is
#   unavailable for colour films (greyed, X100T_M65_MONOCHROMATIC_AVAILABILITY.md), so the cursor cannot reach it.
#   The route keeps every other change (ETERNA, grain STRONG SMALL, Color Chrome WEAK, clarity -2), then UPDATE
#   RECIPE > A_PROV > BACK, then A_PROV applied from RECIPES: BACK must leave the recipe as it was.
ROUTES = {
    'm57-u-page': text(tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', f'ROW{STAMP_PAGE}', OK, 'SHOW'] +
                       sum(([f'ROW{r}', OK, 'SHOW', BACK] for r in range(4)), []) + [BACK, 'SHOW', BACK, 'EXIT']),
    'm64-u-back': text(keys(LIVE, film=14).split() + update(0, 'back') + recipes()),
}
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB')


def argv(arguments):
    out = []
    for key, value in arguments.items():
        if key == 'output' or value in ('None', 'False', None, False):
            continue
        flag = '--' + key.replace('_', '-')
        if value in ('True', True):
            out.append(flag)
        elif isinstance(value, list):
            for v in value:
                out += [flag, str(v)]
        else:
            out += [flag, str(value)]
    return out


def jobs(thumb, tag='tq', extra=None, only=None):
    out = []
    for source, env in SOURCES.items():
        if only and source not in only:
            continue
        arguments = dict(json.loads((RUNS / source / 'run.json').read_text())['arguments'])
        if source in ROUTES:
            arguments['drive'] = ROUTES[source]
        for state, files in (('arm', ''), ('thumb', thumb)):
            out.append((f'm83-{tag}-{state}-{source}', argv(arguments), dict(env, **(extra or {}), X100T_THUMB=files)))
    return out


def run(args):
    def one(job):
        name, arguments, env = job
        environment = {k: v for k, v in os.environ.items() if k not in CLEAN}
        environment.update({k: v for k, v in env.items() if v})
        command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
                   '--output', str(RUNS / name), *arguments]
        with open(RUNS / f'{name}.log', 'w') as log:
            code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=environment).returncode
        (RUNS / f'{name}.exit').write_text(f'{code}\n')
        return name, code
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(one, jobs(args.thumb, args.tag, dict(e.split('=', 1) for e in args.env), args.only)):
            print(name, code, flush=True)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pixels(p):
    from PIL import Image
    with Image.open(p) as im:
        return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()


KEYS = ('failure', 'photos', 'store', 'state', 'peek', 'pickers', 'records_after', 'loaded', 'card_tree', 'ui_settings', 'halt')


def compare(out):
    rows = []
    for source in SOURCES:
        a, b = RUNS / f'm83-{TAG}-arm-{source}', RUNS / f'm83-{TAG}-thumb-{source}'
        row = dict(source=source, exits=[(RUNS / f'{n}.exit').read_text().strip() if (RUNS / f'{n}.exit').exists() else None
                                          for n in (a.name, b.name)])
        if not (a / 'run.json').exists() or not (b / 'run.json').exists():
            row['missing'] = True
            rows.append(row)
            continue
        ja, jb = (json.loads((d / 'run.json').read_text()) for d in (a, b))
        fa = sorted(p.name for p in a.iterdir() if p.is_file() and p.name != 'run.json')
        fb = sorted(p.name for p in b.iterdir() if p.is_file() and p.name != 'run.json')
        row['files'] = len(fa)
        row['file_sets_equal'] = fa == fb
        row['differing_files'] = [n for n in fa if n in fb and sha(a / n) != sha(b / n)]
        row['jpeg_pixels_equal'] = all(pixels(a / n) == pixels(b / n) for n in fa if n.upper().endswith('.JPG') and n in fb)
        row['differing_keys'] = [k for k in KEYS if json.dumps(ja.get(k), sort_keys=True) != json.dumps(jb.get(k), sort_keys=True)]
        pa = [p.get('end_instructions', 0) - p.get('start_instructions', 0) for p in ja.get('passes') or []]
        pb = [p.get('end_instructions', 0) - p.get('start_instructions', 0) for p in jb.get('passes') or []]
        row['pass_instructions'] = [pa, pb]
        row['code_bytes'] = [ja.get('code_bytes'), jb.get('code_bytes')]
        row['equivalent'] = (row['file_sets_equal'] and not row['differing_keys'] and row['jpeg_pixels_equal'] and
                             all(n.endswith(('.png', '.bin', '.jsonl', '.txt')) for n in row['differing_files']))
        rows.append(row)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r['source'], r.get('exits'), r.get('equivalent'), r.get('differing_files'), r.get('differing_keys'), r.get('code_bytes'))


TAG = 'tq'
TIMING_KEYS = {'state': 'tick', 'halt': 'modes'}   # fields that record when, not what


def flat(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f'{p}.{k}')
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flat(v, f'{p}[{i}]')
    else:
        yield p, o


def differing(a, b):
    x, y = dict(flat(a)), dict(flat(b))
    return sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k))


def card_files(run):
    """Path -> SHA-256 of every file on the run's saved card image."""
    from fujimod._native.emulator import CardMedium
    data = json.loads((run / 'run.json').read_text())
    card = CardMedium.restored((run / 'card.bin').read_bytes())
    out = {}

    def walk(entries):
        for e in entries:
            if e['kind'] == 'file':
                out[e['path']] = hashlib.sha256(bytes(card.read(e['path']))).hexdigest()
            walk(e.get('children', []))
    walk(data['card_tree']['entries'])
    return out


def classify(out):
    """Every ARM/Thumb difference compare() found, attributed: a field that records time (ticks, halt instruction
    marks, the route's waited instructions, the pass log's time word, the card's write revision), an EXIF date/time
    string, a peek of an address inside the image (the layouts differ, so the same address names different objects),
    or a card image whose files are all identical. Anything else is listed as unexplained."""
    from x100t_dev import still_effects
    rows = []
    for source in SOURCES:
        a, b = RUNS / f'm83-{TAG}-arm-{source}', RUNS / f'm83-{TAG}-thumb-{source}'
        if not (a / 'run.json').exists() or not (b / 'run.json').exists():
            rows.append(dict(source=source, missing=True))
            continue
        ja, jb = (json.loads((d / 'run.json').read_text()) for d in (a, b))
        found, unexplained = [], []
        for key in KEYS:
            for path in differing(ja.get(key), jb.get(key)):
                if (key == 'state' and path.endswith('.tick')) or (key == 'halt' and path.startswith('.modes')) or \
                        (key == 'card_tree' and path == '.revision'):
                    found.append(('timing', key + path))
                elif key == 'peek' and still_effects.CODE <= int(path[1:].split('[')[0], 16) < still_effects.STATE:
                    found.append(('layout', key + path))
                elif key == 'peek' and path == '.0x5f0000':
                    x, y = bytes.fromhex(ja['peek'][path[1:]]), bytes.fromhex(jb['peek'][path[1:]])
                    words = sorted({i // 4 for i in range(len(x)) if x[i] != y[i]})
                    # x100t_fx word 51 is FX_LOG row 0's "repeat | now << 1" (mod/x100t_still_effects.c)
                    (found if words == [51] else unexplained).append(('timing' if words == [51] else 'state', f'{key}{path} words {words}'))
                elif key == 'photos' and path.endswith('.sha256'):
                    i = int(path.split('[')[1].split(']')[0])
                    name = Path(ja['photos'][i]['path']).name
                    x, y = (a / name).read_bytes(), (b / name).read_bytes()
                    spans = [x[max(0, j - 20):j + 1] for j in range(min(len(x), len(y))) if x[j] != y[j]]
                    date = len(x) == len(y) and all(s[-20:-18].isdigit() or b'2000:' in s for s in spans)
                    (found if date and pixels(a / name) == pixels(b / name) else unexplained).append(('exif-time', f'{key}{path} {name}'))
                else:
                    unexplained.append(('key', key + path))
        for name in sorted(p.name for p in a.iterdir() if p.is_file() and p.name != 'run.json'):
            if not (b / name).exists() or sha(a / name) == sha(b / name):
                continue
            if name == 'chart-route.jsonl':
                paths = set()
                for la, lb in zip((a / name).read_text().splitlines(), (b / name).read_text().splitlines()):
                    paths |= set(differing(json.loads(la), json.loads(lb)))
                (found if paths <= {'.descriptor.waited_instructions'} else unexplained).append(('timing', f'{name} {sorted(paths)}'))
            elif name == 'card.bin':
                same = card_files(a) == card_files(b)
                (found if same else unexplained).append(('card-files-identical' if same else 'card', name))
            elif name.upper().endswith('.JPG') or name.endswith('.png'):
                pass   # JPEG photos are attributed above through run.json; screenshots through the keys
            elif name == 'nand.bin':
                x, y = (a / name).read_bytes(), (b / name).read_bytes()
                spans = [j for j in range(min(len(x), len(y))) if x[j] != y[j]]
                found.append(('stock-record-counters', f'{name} {len(spans)} bytes at {[hex(j) for j in spans]}'))
            else:
                unexplained.append(('file', name))
        rows.append(dict(source=source, attributed=found, unexplained=unexplained))
    Path(out).write_text(json.dumps(rows, indent=1) + '\n')
    for r in rows:
        print(r['source'], 'missing' if r.get('missing') else (len(r['attributed']), r['unexplained']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('out', nargs='?')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--thumb', default=ALL)
    parser.add_argument('--tag', default='tq')
    parser.add_argument('--env', nargs='*', default=[])
    parser.add_argument('--only', nargs='*', default=None)
    args = parser.parse_args()
    global TAG
    TAG = args.tag
    if args.stage == 'run':
        return run(args)
    if args.stage == 'classify':
        return classify(args.out)
    return compare(args.out)


if __name__ == '__main__':
    main()
