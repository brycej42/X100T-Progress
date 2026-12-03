# SPDX-License-Identifier: GPL-2.0-or-later
"""M50: recorded behavior of native recipe management and card film correctness, from the stages of
reports/m50_tools/runs.py. Images are compared on decoded pixels (newest JPEG of a run); RAFs on their CFA data;
card files are read from each kept card image (CardMedium.restored, read only). Counters: x100t_fx_actions
(STATE + 0x27c0), x100t_fx_library (STATE + 0x2600), live effect values (STATE + 0x500), slot recipes (STATE + 0x2400),
all read with --peek. Emulator evidence only; no camera.
Usage: python reports/m50_tools/check.py [--json OUT]"""
import argparse
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m49_tools.library_check import cfa, pixels  # noqa: E402

RUNS = DEV / 'reports/custom-run'
EVERY = [2, 1, 4, 2, 2, 2, 2, 7]
A_PROV = [1, 0, 0, 0, 0, 0, 0, 2]
ACROS = [2, 1, 0, 0, 0, 0, 0, 0]
LIBRARY_CARD = json.loads((DEV / 'reports/m49-prov/cards/library.json').read_text())
COLLISION_CARD = json.loads((DEV / 'reports/m50-prov/cards/collision.json').read_text())
RECIPE_BYTES = 38


def signed(v):
    return v - (1 << 32) if v >> 31 else v


def run(name):
    path = RUNS / name / 'run.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    peek = data.get('peek', {})
    out = dict(pixels=pixels(name), cfa=cfa(name), film=(data.get('shots') or [{}])[-1].get('modes', {}).get('fsim'),
               failure=data.get('failure'))
    if '0x5f27c0' in peek:
        a = struct.unpack('<128I', bytes.fromhex(peek['0x5f27c0']))
        out.update(saves=a[22], save_full=a[23], save_failed=a[24], save_status=signed(a[25]), save_number=a[26],
                   save_bytes=a[29], omitted=a[40], fav_assigned=a[81], fav_removed=a[82], fav_refused=a[83],
                   fav_failed=a[84], fav_status=signed(a[85]), fav_bytes=a[88])
    if '0x5f2600' in peek:
        l = struct.unpack('<16I', bytes.fromhex(peek['0x5f2600']))
        out.update(listed=l[0], loaded=l[1], refused=l[2], partial=l[3], applied=l[5], last=l[7], rows=l[12])
    if '0x5f0500' in peek:
        out['values'] = list(struct.unpack('<8I', bytes.fromhex(peek['0x5f0500'])))
    if '0x5f2400' in peek:
        raw = bytes.fromhex(peek['0x5f2400'])
        out['slot_valid'] = [raw[i * RECIPE_BYTES] for i in range(7)]
    return out


def card_files(name):
    """{path: text} of the FUJIMOD files on a kept card, or None."""
    path = RUNS / name / 'card.bin'
    if not path.exists():
        return None
    from fujimod._native import emulator as native
    medium = native.CardMedium.restored(path.read_bytes())
    files = {}

    def walk(nodes):
        for node in nodes:
            if node['kind'] == 'directory':
                walk(node['children'])
            elif node['path'].startswith('/FUJIMOD/'):
                files[node['path'][1:]] = bytes(medium.read(node['path'])).decode('utf-8', 'replace')
    walk(json.loads(medium.tree()) if isinstance(medium.tree(), str) else medium.tree())
    return files


def host_editor_accepts(text):
    from x100t_dev.recipe_editor import Recipe
    try:
        return Recipe.from_json(json.loads(text)) is not None
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    import x100t_dev  # noqa: F401  (the verified emulator bindings, for the card reader)
    names = ['m50-save-every', 'm50-save-every-b', 'm50-save-every-raw', 'm50-save-collision', 'm50-save-collision-b',
             'm50-save-velvia', 'm50-save-card', 'm50-save-cancel', 'm50-save-nocard', 'm50-save-fullcard', 'm50-save-full',
             'm50-fav-assign', 'm50-fav-replace', 'm50-fav-remove', 'm50-fav-cancel', 'm50-fav-norecipe', 'm50-fav-all',
             'm50-fav-assign-b', 'm50-fav-all-b']
    cuts = [f'm50-cut{c}' for c in (0, 300_000, 1_000_000, 3_000_000, 10_000_000)]
    r = {n: run(n) for n in names + cuts + [c + '-b' for c in cuts]}
    cards = {n: card_files(n) for n in ['m50-save-every', 'm50-save-collision', 'm50-fav-assign', 'm50-fav-replace',
                                        'm50-fav-remove', 'm50-fav-cancel', 'm50-fav-all'] + cuts}
    checks = []

    def check(name, condition):
        checks.append((name, bool(condition)))

    for n in names + cuts:
        check(n + ' ran', r[n] is not None and not r[n]['failure'])
    films = json.loads((DEV / 'reports/m50-prov/card-films.json').read_text())['pairs']
    for base in ('card200 vs cc', 'card201 vs pnh', 'card203 vs eterna', 'card204 vs cneg'):
        check('scene: ' + base + ' pixel-identical', films[base]['equal'])
    check('scene: card200 differs from PROVIA', not films['card200 vs provia']['equal'])
    if all(r[n] for n in names):
        e = r['m50-save-every']
        saved = (cards['m50-save-every'] or {}).get('FUJIMOD/RECIPES/REC00001.JSN')
        check('save: one file REC00001, status 0, nothing left out', e['saves'] == 1 and e['save_status'] == 0 and e['save_number'] == 1
              and e['omitted'] == 0 and saved is not None and len(saved) == e['save_bytes'])
        obj = json.loads(saved) if saved else {}
        check('save: the host editor reads the file', saved is not None and host_editor_accepts(saved))
        check('save: the file holds the live settings', obj.get('film_simulation') == 'Eterna' and obj.get('grain_roughness') == 'Strong'
              and obj.get('grain_size') == 'Large' and obj.get('halation_strength') == 'Ultra' and obj.get('halation_color') == 'Neutral'
              and obj.get('halation_size') == 'Large' and obj.get('color_chrome_effect') == 'Strong' and obj.get('color_chrome_fx_blue') == 'Strong'
              and obj.get('clarity') == -2 and obj.get('name') == 'REC00001')
        check('save: library refreshed at once (1 row)', e['rows'] == 1 and e['loaded'] == 1)
        b = r['m50-save-every-b']
        check('restart: the saved recipe lists and applies; values, film, chart = when saved', b['loaded'] == 1 and b['values'] == EVERY
              and b['film'] == 14 and b['pixels'] == e['pixels'])
        raw = r['m50-save-every-raw']
        manual = run('m49-manual-every-raw')
        check('restart RAW+JPEG: JPEG and CFA = the same settings by hand (m49-manual-every-raw)', manual and raw['pixels'] == manual['pixels']
              and raw['cfa'] is not None and raw['cfa'] == manual['cfa'])
        c = r['m50-save-collision']
        kept = (cards['m50-save-collision'] or {})
        check('collision: REC00001 kept byte for byte, REC00002 created', c['save_number'] == 2 and c['save_status'] == 0
              and kept.get('FUJIMOD/RECIPES/REC00001.JSN') == COLLISION_CARD['FUJIMOD/RECIPES/REC00001.JSN']
              and 'FUJIMOD/RECIPES/REC00002.JSN' in kept)
        cb = r['m50-save-collision-b']
        check('collision restart: both listed; REC00002 applies the saved settings', cb['loaded'] == 2 and cb['values'] == EVERY and cb['film'] == 14)
        v = r['m50-save-velvia']
        check('hidden film: saved and re-applied (film 3)', v['saves'] == 1 and v['film'] == 3 and v['values'] == [0] * 8)
        k = r['m50-save-card']
        check('card film: saved and re-applied (film 24)', k['saves'] == 1 and k['film'] == 24 and k['values'] == [0] * 8)
        check('cancel: nothing saved', r['m50-save-cancel']['saves'] == 0 and r['m50-save-cancel']['save_failed'] == 0
              and r['m50-save-cancel']['rows'] == 0)
        n = r['m50-save-nocard']
        check('no card: refused (NO CARD), no RECIPES row', n['saves'] == 0 and n['save_failed'] == 1 and n['save_status'] == -21 and n['rows'] == 0)
        f = r['m50-save-fullcard']
        check('full card: write fails, nothing listed', f['saves'] == 0 and f['save_failed'] == 1 and f['save_status'] != 0 and f['rows'] == 0)
        m = r['m50-save-full']
        check('library full: refused, 32 rows kept', m['saves'] == 0 and m['save_full'] == 1 and m['save_status'] == -20 and m['rows'] == 32)
        settings = lambda run_name: json.loads((cards[run_name] or {}).get('FUJIMOD/SETTINGS.JSN', '{}'))
        a = r['m50-fav-assign']
        sa = settings('m50-fav-assign')
        check('favorite assign: C1 = A_PROV.JSN, the rest of SETTINGS.JSN kept', a['fav_assigned'] == 1 and a['fav_status'] == 0
              and sa.get('recipes') == {'c1': 'A_PROV.JSN', 'c2': 'B_CC.JSN', 'c5': 'H_ALL.JSN'} and sa.get('films') == {'hidden': [3]})
        check('favorite assign: C1 recall applies it', a['values'] == A_PROV and a['film'] == 0)
        p = r['m50-fav-replace']
        check('favorite replace: C2 = C_ACROS.JSN, recall applies it', p['fav_assigned'] == 1
              and settings('m50-fav-replace').get('recipes') == {'c2': 'C_ACROS.JSN', 'c5': 'H_ALL.JSN'} and p['values'] == ACROS and p['film'] == 20)
        d = r['m50-fav-remove']
        check('favorite remove: C2 removed, its slot recipe cleared', d['fav_removed'] == 1
              and settings('m50-fav-remove').get('recipes') == {'c5': 'H_ALL.JSN'} and d['slot_valid'][1] == 0)
        check('favorite cancel: SETTINGS.JSN unchanged', r['m50-fav-cancel']['fav_assigned'] == 0
              and (cards['m50-fav-cancel'] or {}).get('FUJIMOD/SETTINGS.JSN') == LIBRARY_CARD['FUJIMOD/SETTINGS.JSN'])
        o = r['m50-fav-norecipe']
        check('favorite with no recipe applied: refused, nothing written', o['fav_refused'] == 1 and o['fav_status'] == -30 and o['fav_assigned'] == 0)
        al = r['m50-fav-all']
        check('all seven slots assigned; C7 recall applies', al['fav_assigned'] == 7
              and settings('m50-fav-all').get('recipes') == {f'c{i}': 'A_PROV.JSN' for i in range(1, 8)} and al['values'] == A_PROV)
        check('restart: C1 recall after a cold boot', r['m50-fav-assign-b']['values'] == A_PROV and r['m50-fav-assign-b']['film'] == 0)
        check('restart: C7 recall after a cold boot', r['m50-fav-all-b']['values'] == A_PROV)
    for c in cuts:
        b, files = r[c + '-b'], cards[c] or {}
        if not b:
            check(c + ': restart ran', False)
            continue
        saved = files.get('FUJIMOD/RECIPES/REC00001.JSN')
        intact = all(files.get(p) is not None for p in ('FUJIMOD/FILMS/200.JSN', 'FUJIMOD/SETTINGS.JSN'))
        whole = saved is not None and host_editor_accepts(saved)
        check(f'{c}: other files intact; restart lists the saved recipe only when whole', intact and not b['failure']
              and b['loaded'] == (1 if whole else 0) and b['refused'] == (1 if saved is not None and not whole else 0))
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out = dict(runs=r, checks=dict(checks), cut_files={c: sorted(p for p in (cards[c] or {}) if 'RECIPES' in p) for c in cuts})
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
