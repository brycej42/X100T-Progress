# SPDX-License-Identifier: GPL-2.0-or-later
"""M51: the size-optimized default build and the spill experiment against the runs they repeat (reports/m51_tools/runs.py).
Images compared on decoded pixels (newest JPEG); RAFs on CFA data; card files read from kept card images; counters and
live values from each run's --peek; still-pass cost from each run's pass record. Also the image budget (M50 final against
M51) and the spill watch. Emulator evidence only; no camera.
Usage: python reports/m51_tools/check.py [--json OUT]"""
import argparse
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m49_tools.library_check import cfa, pixels  # noqa: E402
from m50_tools.check import card_files, run as m50_run  # noqa: E402

RUNS = DEV / 'reports/custom-run'
VALIDATE = {'m51-v-manual-every': 'm49-manual-every', 'm51-v-manual-every-raw': 'm49-manual-every-raw',
            'm51-v-scene-card200': 'm50-scene-card200', 'm51-v-lib-every': 'm49-lib-every', 'm51-v-save-every': 'm50-save-every',
            'm51-v-fav-assign': 'm50-fav-assign', 'm51-v-lib-c2': 'm49-lib-c2', 'm51-v-lib-reset': 'm49-lib-reset'}
SPILL = {'m51-s-manual-every': 'm51-v-manual-every', 'm51-s-manual-every-raw': 'm51-v-manual-every-raw',
         'm51-s-scene-card200': 'm51-v-scene-card200', 'm51-s-lib-every': 'm51-v-lib-every', 'm51-s-save-every': 'm51-v-save-every'}
KEYS = ('values', 'film', 'saves', 'save_status', 'save_number', 'save_bytes', 'fav_assigned', 'fav_status', 'loaded', 'rows',
        'applied', 'last')


def report(name):
    path = RUNS / name / 'run.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    out = m50_run(name) or {}
    m49 = data.get('peek', {}).get('0x5f2600')
    if m49 and 'loaded' not in out:
        import struct
        l = struct.unpack('<16I', bytes.fromhex(m49))
        out.update(loaded=l[1], rows=l[12], applied=l[5], last=l[7])
    passes = data.get('passes') or []
    out['pass_instructions'] = passes[0]['end_instructions'] - passes[0]['start_instructions'] if passes else None
    out['code_bytes'] = data.get('code_bytes')
    out['memory_layout'] = data.get('memory_layout')
    out['failure'] = data.get('failure')
    return out


def same(a, b):
    """Which compared fields differ (None values on both sides are not compared)."""
    differ = [k for k in ('pixels', 'cfa') + KEYS if k in a and k in b and (a[k] is not None or b[k] is not None) and a[k] != b[k]]
    return differ


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    import x100t_dev  # noqa: F401  (verified emulator bindings, for card files)
    checks, out = [], dict(pairs={}, spill={})

    def check(name, condition):
        checks.append((name, bool(condition)))

    for new, old in VALIDATE.items():
        a, b = report(new), report(old)
        check(new + ' ran', a is not None and not a['failure'])
        if a and b:
            differ = same(a, b)
            out['pairs'][new] = dict(original=old, differ=differ, pass_instructions=[b['pass_instructions'], a['pass_instructions']])
            check(f'{new} = {old} (pixels, RAW, values, counters)', not differ)
    files = lambda run: {k: v for k, v in (card_files(run) or {}).items() if 'RECIPES/REC' in k or k.endswith('SETTINGS.JSN')}
    check('save: the M51 file is byte-identical to M50\'s', files('m51-v-save-every') == files('m50-save-every') != {})
    check('favorite: SETTINGS.JSN byte-identical to M50\'s', files('m51-v-fav-assign').get('FUJIMOD/SETTINGS.JSN')
          == files('m50-fav-assign').get('FUJIMOD/SETTINGS.JSN') is not None)
    every = out['pairs'].get('m51-v-manual-every', {}).get('pass_instructions')
    check('still pass cost within 0.5 % of M49 (every effect; board instructions, all cores)',
          every and every[0] and abs(every[1] - every[0]) <= 0.005 * every[0])
    off = report('m51-v-playback-off')
    check('playback and auto power-off complete', off is not None and not off['failure'])
    for new, old in SPILL.items():
        a, b = report(new), report(old)
        check(new + ' ran', a is not None and not a['failure'])
        if a and b:
            differ = same(a, b)
            out['spill'][new] = dict(default=old, differ=differ, code_bytes=[b['code_bytes'], a['code_bytes']],
                                     pass_instructions=[b['pass_instructions'], a['pass_instructions']],
                                     layout=a['memory_layout'])
            check(f'spill {new} = default {old}', not differ)
    watch = json.loads((RUNS / 'm51-s-watch/run.json').read_text()).get('watch') if (RUNS / 'm51-s-watch/run.json').exists() else None
    if watch:
        pages = sorted({k.split()[1] for k in watch['writes']})
        spill = json.loads((RUNS / 'm51-s-watch/run.json').read_text()).get('memory_layout', {}).get('spill experiment', {})
        end = 0x2488000 + (spill.get('used') or 0)
        out['spill_watch'] = dict(records=watch['records'], violation=watch['violation'], pages=pages, extent_end=hex(end))
        writers = {k.split()[2] for k in watch['writes'] if k.startswith('cpu')}
        own = all(w != 'pc=None' and 0x5a0000 <= int(w[3:], 16) < 0x5f0000 for w in writers)
        out['spill_watch']['writers'] = sorted(writers)
        check('spill watch: every recorded write inside the .spill extent, by mod code or the installer', pages and own
              and all(0x2488000 <= int(p, 16) < end for p in pages) and all(k.split()[0] in ('cpu-write', 'host-write') for k in watch['writes']))
    rest = RUNS / 'm51-s-watch-rest/run.json'
    if rest.exists():
        w = json.loads(rest.read_text())['watch']
        out['spill_watch_rest'] = dict(range=['0x24b7000', '0x2568000'], records=w['records'], violation=w['violation'])
        check('spill watch: nothing touches the claimed range past the extent (RAW+JPEG, power-off)', w['records'] == 0 and not w['violation'])
    else:
        check('spill watch rest ran', False)
    m50 = json.loads((RUNS / 'm50-fav-all/run.json').read_text())['code_bytes']
    m51 = (report('m51-v-manual-every') or {}).get('code_bytes')
    spill_bytes = (report('m51-s-manual-every') or {}).get('code_bytes')
    out['budget'] = dict(m50_image=m50, m51_image=m51, reclaimed=m50 - m51 if m51 else None, spill_experiment_image=spill_bytes,
                         limit=0x50000)
    check('M51 image smaller than M50\'s by over 20 KB', m51 and m50 - m51 > 20_000)
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
