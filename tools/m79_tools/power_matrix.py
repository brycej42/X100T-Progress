# SPDX-License-Identifier: GPL-2.0-or-later
"""M79 Track A (X100T_M79_B20_POWER_STATE.md): the B-20 power-state matrix from the experimental runs in m60/qual79 (and
M78's PC AUTO SAVE runs in m60/qual78), read only. For each run: the build, the stage (A = stock, no mod), the AUTO POWER
OFF setting the steps chose through native keys (stock default 2 MIN when the steps do not set it), the last key press,
the supply-off (power hold FFF88084 bit 0 released, the emulator's NativeError) and the idle time between them in
virtual seconds (12,000,000 ticks per second, the X100T body's timer rate), or the idle time a trace covered without
one. Writes reports/m79-prov/power/b20_matrix.json.

    python reports/m79_tools/power_matrix.py"""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
EXP = DEV.parents[2] / 'm59-experimental/m60'
OUT = DEV / 'reports/m79-prov/power/b20_matrix.json'
TICKS = 12_000_000
RUNS = {   # run: (directory, AUTO POWER OFF, operation)
    'm79-a-idle-rec': ('qual79', '2 MIN', 'shooting mode, no key after boot'),
    'm79-a-idle-play': ('qual79', '2 MIN', 'playback of a 3:2 FINE+RAW pair, no further key'),
    'm79-a-resize-32': ('qual79', '2 MIN', 'RESIZE of the 3:2 JPEG, completed'),
    'm79-a-resize-6524': ('qual79', '2 MIN', 'RESIZE of the 65:24 JPEG, CANNOT EXECUTE'),
    'm79-a-resize-6524-active': ('qual79', '2 MIN', 'as m79-a-resize-6524, then DISP/BACK every 300 M instructions'),
    'm79-a-idle-play-apooff': ('qual79', 'OFF', 'as m79-a-idle-play after AUTO POWER OFF OFF'),
    'm79-a-resize-6524-apooff': ('qual79', 'OFF', 'as m79-a-resize-6524 after AUTO POWER OFF OFF'),
    'm79-a-idle-play-apo5': ('qual79', '5 MIN', 'as m79-a-idle-play after AUTO POWER OFF 5 MIN'),
    'm79-a-resize-6524-apo5': ('qual79', '5 MIN', 'as m79-a-resize-6524 after AUTO POWER OFF 5 MIN'),
    'm79-a-idle-rec-b9': ('qual79', '2 MIN', 'as m79-a-idle-rec on candidate build 9'),
    'm79-a-resize-6524-b9': ('qual79', '2 MIN', 'as m79-a-resize-6524 on candidate build 9'),
    'm79-b-pcset-trace-b7': ('qual79', '2 MIN', 'M78 PC AUTO SAVE registration scan (build 7), traced after the last OK'),
    'm78-b-pcset-nocap': ('qual78', '2 MIN', 'M78 PC AUTO SAVE registration scan (build 7), B-20 as M78 recorded it'),
    'm78-c2-resize-6524': ('qual78', '2 MIN', 'M78 RESIZE of 65:24 with the M78 mod (build 4), B-20 as M78 recorded it'),
}


def summary(name, where, apo, operation):
    run = EXP / where / name
    report = run / 'report.json'
    if not report.exists():
        return dict(run=f'm59-experimental/m60/{where}/{name}', status='not finished')
    d = json.loads(report.read_text())
    steps = d.get('steps', [])
    keys = [s for s in steps if str(s.get('step', '')).startswith('P:')]
    last = keys[-1] if keys else None
    traces = d.get('traces') or []
    trace = traces[-1] if traces else {}
    off = trace.get('supply_off')
    error = d.get('error') or ''
    out = dict(run=f'm59-experimental/m60/{where}/{name}', build=d.get('build'),
               stage=(run.parent / f'{name}-stage.txt').read_text().strip() if (run.parent / f'{name}-stage.txt').exists() else None,
               auto_power_off=apo, operation=operation, error=error or None,
               last_key=dict(step=last['step'], ticks=last['ticks']) if last else None)
    if off and last:
        out['supply_off_ticks'] = off['ticks']
        out['idle_seconds_at_supply_off'] = round((off['ticks'] - last['ticks']) / TICKS, 2)
    elif 'supply off' in error and last:
        out['idle_seconds_at_supply_off'] = None
        out['note'] = 'supply-off outside a trace; the step it ended is the last recorded step'
    samples = trace.get('samples') or []
    if samples and last:
        out['traced_idle_seconds'] = round((samples[-1]['ticks'] - last['ticks']) / TICKS, 1)
        out['trace_screens'] = sorted({s['png_sha'][:16] for s in samples})
    if not last and samples:
        out['traced_seconds_from_boot_trace'] = round((samples[-1]['ticks'] - samples[0]['ticks']) / TICKS, 1)
    return out


def main():
    rows = {n: summary(n, *v) for n, v in RUNS.items()}
    fit = [(r['auto_power_off'], r['idle_seconds_at_supply_off']) for r in rows.values()
           if r.get('idle_seconds_at_supply_off') and r.get('stage') == 'A']
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(schema=1, ticks_per_second=TICKS, runs=rows, stock_idle_fit=fit), indent=1) + '\n')
    for n, r in rows.items():
        print(n, r.get('build'), r.get('auto_power_off'), r.get('idle_seconds_at_supply_off'), r.get('traced_idle_seconds'),
              (r.get('error') or '-')[:40])


if __name__ == '__main__':
    main()
