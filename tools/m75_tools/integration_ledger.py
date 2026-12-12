# SPDX-License-Identifier: GPL-2.0-or-later
"""M75 upstream integration ledger: M74's generated ledger (reports/m74-prov/integration_ledger.json, 78 records) with only
the records M75 affects updated; every other record is carried unchanged. M75's facts are appended to the M74 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M75 inventory
(reports/m75_tools/inventory.py). No upstream source was copied in M75: the aspect crop is stock's own encoder window
set through the mod's hooks; the X70 framing, surround-view and desqueeze mods were read as architectural reference only.
Writes reports/m75-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m75_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m74-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m75-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m75-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M75 final)'
M75_TESTS = 'tests/test_m75_shape_and_aspect.py'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            SET=dict(existing_tests=TESTS + '; ' + M75_TESTS),
            APPEND=dict(x100t_evidence='M75: IMAGE SIZE adds 65:24, 4:3 and 5:4 at L, M and S through the native picker '
                                       '(keys 13-21); each is an exactly centered crop of the stock 3:2 encode set in the '
                                       'encoder input and packet; Exif equals each encoded image (crop and Exif share one '
                                       'size predicate; the RAF 1920x1280 preview keeps stock); RAW never cropped, CFA '
                                       'byte-identical; footer dimensions native; effects, qualities, film BKT, burst, '
                                       'switching and a power cycle photographed (X100T_M75_HANDOFF.md)',
                        remaining_work='M75: other ratios, custom ratios and hide; native remaining-frames figure (B-16); '
                                       'Q shows L 3:2 for an added ratio; live-view boundary (B-15); camera evidence (B-01)')),
        inv('SURROUND VIEW / DESQUEEZE / DESQUEEZE JPEG'): dict(
            APPEND=dict(remaining_work='M75: overlay canvas-packet routine not located on the X100T (B-15); '
                                       'live-view scale routines matched (0x96b078, 0x1204fd8) but not exercised '
                                       '(X100T_M75_SURROUND_VIEW_DESQUEEZE.md)')),
        inv('FRAMING GUIDELINE (grids, golden ratio/spiral, dynamic symmetry)'): dict(
            APPEND=dict(remaining_work='M75: no X100T match for the X70 framing library drawing routines (B-15); no '
                                       'aspect boundary drawn (X100T_M75_FRAMING_GUIDELINES.md)')),
    }

def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    inventory = {i + 1: r for i, r in enumerate(json.loads(INVENTORY.read_text(encoding='utf-8'))['features'])}
    todo = updates()
    rows, changed = [], []
    for r in base['records']:
        r = dict(r)
        if r['id'] in todo:
            u = todo[r['id']]
            unknown = (set(u.get('SET', {})) | set(u.get('APPEND', {}))) - set(m64.FIELDS)
            if unknown:
                raise SystemExit('unknown fields %s' % sorted(unknown))
            r.update(u.get('SET', {}))
            for field, text in u.get('APPEND', {}).items():
                before = r.get(field) or ''
                r[field] = (before + '; ' if before else '') + text
            changed.append(r['id'])
        if r['id'].startswith('INV-'):
            r['local_status'] = inventory[int(r['id'][4:])]['status']
        rows.append(r)
    if sorted(changed) != sorted(todo) or len(rows) != 78:
        raise SystemExit('ledger records differ from M74')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M75', 'date': '2026-12-10', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M75)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m75_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m75-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
