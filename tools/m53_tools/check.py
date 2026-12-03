# SPDX-License-Identifier: GPL-2.0-or-later
"""M53 evidence checks (X100T_M53_PERSISTENCE.md, X100T_M53_NATIVE_RECIPE_EDITOR.md): the restart discrepancy and its harness
fix, DUPLICATE RECIPE and DELETE RECIPE (card files byte for byte, the mod's report words, cold boots, photographic
equivalence), memory. Emulator evidence only. Usage: python reports/m53_tools/check.py [--json OUT]"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m49_tools.library_check import pixels  # noqa: E402
from m50_tools.check import card_files  # noqa: E402

RUNS = DEV / 'reports/custom-run'
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'
REPORT = ('done', 'refused', 'failed', 'status', 'stage', 'position', 'number', 'planned')
BOUND = 'SD write exceeds sparse allocation bound'


def report(run):
    path = RUNS / run / 'run.json'
    return json.loads(path.read_text()) if path.exists() else None


def booted_film(run):
    found = re.findall(r'"fsim": (\d+)', json.dumps(report(run) or {}))
    return int(found[0]) if found else None


def manage(run):
    """DUPLICATE and DELETE report words (x100t_fx_manage words 40-47 and 104-111), statuses signed."""
    words = struct.unpack('<128I', bytes.fromhex(report(run)['peek']['0x5f2a00']))
    out = {}
    for name, base in (('duplicate', 40), ('delete', 104)):
        row = dict(zip(REPORT, words[base:base + 8]))
        row['status'] = struct.unpack('<i', struct.pack('<I', row['status']))[0]
        out[name] = row
    return out


def library_rows(run):
    return struct.unpack('<16I', bytes.fromhex(report(run)['peek']['0x5f2600']))[12]


def as_bytes(value):
    return value.encode() if isinstance(value, str) else bytes(value)


def files(run):
    return {k.split('FUJIMOD/')[-1]: as_bytes(v) for k, v in (card_files(run) or {}).items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    import x100t_dev  # noqa: F401  (verified emulator bindings, for card files)
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    # ---- restart persistence ----
    rows = {}
    for film, value in (('eterna', 14), ('velvia', 3)):
        for how in ('live', 'shot', 'raw', 'halt'):
            name = f'm53-r-{film}-{how}'
            saved, boot = report(name), report(name + '-b')
            rows[name] = dict(nand=(saved or {}).get('nand_sha256'), halt=((saved or {}).get('halt') or {}).get('kind'),
                              booted_film=booted_film(name + '-b'), failure=(boot or {}).get('failure'))
        for how in ('shot', 'raw'):
            name = f'm53-f-{film}-{how}'
            saved, boot = report(name), report(name + '-b')
            rows[name] = dict(save_point=(saved or {}).get('save_point'), booted_film=booted_film(name + '-b'),
                              failure=(boot or {}).get('failure'))
        check(f'{film}: saved without stock power-off (no shot, JPEG shot) -> boots as ASTIA (1)',
              rows[f'm53-r-{film}-live']['booted_film'] == 1 and rows[f'm53-r-{film}-shot']['booted_film'] == 1)
        check(f'{film}: saved after stock power-off (--halt) -> kept', rows[f'm53-r-{film}-halt']['booted_film'] == value)
        check(f'{film}: harness fix (--save-media powers off first) -> kept, shot pixel-identical to M52',
              rows[f'm53-f-{film}-shot']['save_point'] == 'after stock power-off' and rows[f'm53-f-{film}-shot']['booted_film'] == value
              and pixels(f'm53-f-{film}-shot-b') == pixels(f'm52-a-{film}'))
        check(f'{film}: RAW+JPEG card boots refused by the emulator card model, before and after the fix (recorded limit)',
              all(BOUND in (rows[n]['failure'] or '') for n in (f'm53-r-{film}-raw', f'm53-f-{film}-raw')))
    live = {rows[f'm53-r-{f}-{h}']['nand'] for f in ('eterna', 'velvia') for h in ('live', 'shot', 'raw')}
    check('NAND saved without power-off is identical whatever film or capture (the choice never reached NAND)', len(live) == 1)
    check('NAND saved after power-off differs per film', rows['m53-r-eterna-halt']['nand'] != rows['m53-r-velvia-halt']['nand'])
    out['persistence'] = rows

    # ---- DUPLICATE and DELETE ----
    spec = {k.split('FUJIMOD/')[-1]: as_bytes(v) for k, v in json.loads(LIBRARY.read_text()).items()}
    out['manage'] = {}
    for run in ('m53-m-dup', 'm53-m-del', 'm53-m-del-fav', 'm53-m-dup-cancel', 'm53-m-del-cancel', 'm53-m-dup-full'):
        got = files(run)
        out['manage'][run] = dict(report=manage(run), rows=library_rows(run), failure=(report(run) or {}).get('failure'),
                                  missing=[k for k in spec if got and k not in got],
                                  changed=[k for k in spec if k in got and got[k] != spec[k]],
                                  new=sorted(k for k in got if k not in spec))
    m = out['manage']
    check('no manage run failed', not any(r['failure'] for r in m.values()))
    dup = m['m53-m-dup']
    check('DUPLICATE: done, REC00001.JSN created, library 10 -> 11',
          dup['report']['duplicate']['done'] == 1 and dup['report']['duplicate']['number'] == 1 and dup['rows'] == 11
          and 'RECIPES/REC00001.JSN' in dup['new'])
    check('DUPLICATE: the copy is byte-identical to B_CC.JSN; every original file unchanged',
          files('m53-m-dup').get('RECIPES/REC00001.JSN') == spec['RECIPES/B_CC.JSN'] and not dup['changed'] and not dup['missing'])
    check('DUPLICATE: the copy applied = the original applied (pixels)', pixels('m53-m-dup-apply') == pixels('m53-m-apply-cc'))
    dele = m['m53-m-del']
    check('DELETE: done, only A_PROV.JSN removed, library 10 -> 9, SETTINGS.JSN unchanged',
          dele['report']['delete']['done'] == 1 and dele['missing'] == ['RECIPES/A_PROV.JSN'] and not dele['changed'] and dele['rows'] == 9)
    fav = m['m53-m-del-fav']
    check('DELETE of a favorite (B_CC, C2): refused (-42), nothing changed',
          fav['report']['delete']['refused'] == 1 and fav['report']['delete']['status'] == -42 and not fav['missing'] and not fav['changed'] and fav['rows'] == 10)
    for run in ('m53-m-dup-cancel', 'm53-m-del-cancel'):
        r = m[run]
        check(f'{run}: CANCEL writes nothing', not r['missing'] and not r['changed'] and not r['new'] and r['rows'] == 10
              and r['report']['duplicate']['done'] == 0 and r['report']['delete']['done'] == 0)
    full = m['m53-m-dup-full']['report']['duplicate']
    check('DUPLICATE with 32 recipes: refused (library full, -41)', full['refused'] == 1 and full['status'] == -41)
    check('cold boot from the duplicate card lists 11; from the delete card 9',
          library_rows('m53-m-dup-b') == 11 and library_rows('m53-m-del-b') == 9)

    # ---- memory ----
    layout = (report('m53-m-dup') or {}).get('memory_layout') or {}
    image = (report('m53-m-dup') or {}).get('code_bytes')
    out['memory'] = dict(mod_image=image, m52_mod_image=299428, cost=image - 299428 if image else None, layout=layout)
    check('memory: mod image within its region with >= 20,000 bytes headroom', image and 0x50000 - image >= 20000)
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
