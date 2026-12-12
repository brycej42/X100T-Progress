# SPDX-License-Identifier: GPL-2.0-or-later
"""M68 Track A: where a RAW conversion is when the emulated camera powers off (X100T_M68_RAW_CONVERSION_COMPLETION.md).
Experimental emulator (build 4), mod replayed from reports/m67-prov/plan-final by experimental/m63_loader/run.py, with
the run.py TRACE step (read-only sampling). Emulator only; no camera.

    python reports/m68_tools/completion.py steps QUAL_DIR       # writes NAME-steps.txt, NAME-args.txt, runs.txt
    python reports/m68_tools/completion.py check QUAL_DIR OUT.json

Runs:
  m68-t-E      the M67 conversion of effect E (same card, FXSETS.BIN, shot and picks), with the fixed wait after
               development replaced by TRACE: 20 M slices up to 4,000 M, sampling the mod's RUNS word (x100t_fx word 1),
               the conversion's marked/pass words (x100t_raw words 22/23), the screen and the card's DCIM files
  m68-t-idle   a plain shot, playback, no further key: TRACE alone, measuring when stock powers off an idle camera
  m68-a-E      as m68-t-E after SETUP > POWER MANAGEMENT > AUTO POWER OFF > OFF set through native keys first
               (steps from APO_OFF, established from screenshots in m68-n-setup)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import OK, develop, open_conversion, pick, shooting  # noqa: E402
from m67_tools.conv_matrix import EFFECTS, STATS, WAITS  # noqa: E402

FX_RUNS, RAW_WORDS = (0x5f0004, 4), (0x5f17f8, 8)          # x100t_fx word 1; x100t_raw words 22-23
TRACE = 'TRACE:20:4000:0x5f0004:4:0x5f17f8:8'
QUAL67M = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual67m')
TRACED = ['expired', 'negative', 'mono', 'combined', 'grain', 'off']
APO_OFF = None       # filled from the m68-n-setup screenshots


def conversion(name, before=()):
    values, film, _ = EFFECTS[name]
    shot, _ = WAITS.get(name, (0, 0))
    opened = open_conversion()
    if shot:
        opened = opened[:1] + [f'R:{shot}'] + opened[1:]
    dev = develop()
    trigger = dev.index('P:menu_ok_button::4') + 1
    return list(before) + shooting(0) + opened + STATS + pick(film) + [OK] + dev[:trigger] + [TRACE] + STATS + ['SAVE']


def runs():
    out = {f'm68-t-{n}': (conversion(n), n) for n in TRACED}
    out['m68-t-idle'] = (shooting(0) + ['SHOT', 'P:playback_button', 'TRACE:50:6000:0x5f0004:4'], None)
    if APO_OFF:
        for n in TRACED:
            out[f'm68-a-{n}'] = (conversion(n, APO_OFF), n)
    return out


def write_steps(qual):
    qual.mkdir(parents=True, exist_ok=True)
    names = []
    for name, (steps, effect) in runs().items():
        (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
        args = ''
        if effect:
            fx = QUAL67M / f'm67-c-{effect}-FXSETS.BIN'
            args = f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()} --save-on-supply-off'
        (qual / f'{name}-args.txt').write_text(args + '\n')
        names.append(name)
    (qual / 'runs.txt').write_text('\n'.join(names) + '\n')
    print('\n'.join(names))


def summarize(report):
    out = []
    for t in report.get('traces', []):
        first = t['samples'][0]
        base = set(map(tuple, first.get('dcim', [])))
        events, prev = [], None
        for s in t['samples']:
            runs = int.from_bytes(bytes.fromhex(s['bytes'][0]), 'little') if s['bytes'] else None
            raw = bytes.fromhex(s['bytes'][1]) if len(s['bytes']) > 1 else b''
            marked = int.from_bytes(raw[:4], 'little') if raw else None
            passes = int.from_bytes(raw[4:6], 'little') if raw else None
            new = sorted(set(map(tuple, s.get('dcim', []))) - base)
            state = (runs, marked, passes, tuple(new), s.get('png') is not None)
            key = state[:4]
            if key != prev or s.get('png'):
                events.append(dict(instructions=s['instructions'], ticks=s['ticks'], seconds=round(s['ticks'] / 12e6, 2),
                                   runs=runs, marked=marked, passes=passes, new_files=new, png=s.get('png')))
            prev = key
        out.append(dict(start=t['start'], start_seconds=round(t['start_ticks'] / 12e6, 2), samples=len(t['samples']),
                        events=events, supply_off=t.get('supply_off')))
    return out


def last_key(report):
    """Instructions and ticks at the end of the last key step (P:) before the first TRACE."""
    first_trace = report['traces'][0]['step'] if report.get('traces') else len(report['steps'])
    keys = [s for s in report['steps'][:first_trace] if str(s['step']).startswith('P:')]
    return dict(step=keys[-1]['step'], instructions=keys[-1]['instructions'], ticks=keys[-1]['ticks'],
                seconds=round(keys[-1]['ticks'] / 12e6, 2)) if keys else None


def check(qual, out):
    result = {}
    for name in (qual / 'runs.txt').read_text().split():
        p = qual / name / 'report.json'
        if not p.exists():
            result[name] = dict(missing=True)
            continue
        r = json.loads(p.read_text())
        traces = summarize(r)
        lk = last_key(r)
        off = traces[0]['supply_off'] if traces else None
        result[name] = dict(error=r.get('error'), last_key=lk, traces=traces,
                            off_after_last_key_seconds=round((off['ticks'] - lk['ticks']) / 12e6, 2) if off and lk else None,
                            saves=[[f['path'] for f in s['files'] if f['path'].startswith('/DCIM')] for s in r.get('saves', [])])
    Path(out).write_text(json.dumps(result, indent=1))
    for k, v in result.items():
        print(k, v.get('error'), 'off after last key', v.get('off_after_last_key_seconds'), 'saves', v.get('saves'))


if __name__ == '__main__':
    if sys.argv[1] == 'steps':
        write_steps(Path(sys.argv[2]))
    else:
        check(Path(sys.argv[2]), sys.argv[3])
