# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 4: summarize the power-off evidence into reports/m38-prov/power_off.json from the raw run records
(exit files, probe traces, integrity files, run.json halts). Read only. No camera."""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m38-prov/power_off.json'


def trace(name):
    return [json.loads(line) for line in (RUNS / (name + '.trace.jsonl')).read_text().splitlines()]


def exit_of(name):
    return json.loads((RUNS / (name + '.exit')).read_text())


def halt_of(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    return dict(kind=r['halt']['kind'], second=r['halt']['second'], message=r['halt'].get('message', '')[:120])


def main():
    crashes = {}
    for name in ('m38-crash-full', 'm38-crash2-full', 'm38-crash3-full', 'm38-crash-fixed-full', 'm38-crash-fixed-fine-full',
                 'm38-crash-fixed-state-full'):
        rows = trace(name)
        coarse = [r for r in rows if len(r) in (4, 6)]        # the first trace predates the store and card fields
        recorded = [r for r in rows if len(r) >= 6]
        crashes[name] = dict(exit=exit_of(name)['exit_hex'], chunks=len(coarse), last_row_instructions=rows[-1][1],
                             last_row_pcs=rows[-1][3],
                             store_states=sorted({tuple(r[4][:3]) for r in recorded}) if recorded else 'not recorded',
                             card_busy_ever=any(r[5][1] for r in recorded) if recorded else 'not recorded',
                             mod_text_equal_to_build=json.loads((RUNS / (name + '.trace.integrity.json')).read_text())['text_equal_to_build'])
    base, fixed = trace('m38-crash-full'), trace('m38-crash-fixed-full')
    same_pre = [trace(n) for n in ('m38-crash2-full', 'm38-crash3-full')]
    same_fixed = [trace(n) for n in ('m38-crash-fixed-fine-full', 'm38-crash-fixed-state-full')]
    step = [r for r in trace('m38-crash-fixed-state-full') if len(r) == 7 and r[1] >= 21061673200]
    states = sorted(RUNS.glob('m38-crash-fixed-state-full.trace.jsonl.state-*.json'))
    report = dict(
        schema='m38-power-off-1',
        crash=crashes,
        deterministic_pre_fix=all(all(x[:4] == y[:4] for x, y in zip(base, t)) for t in same_pre),
        deterministic_fixed=all(all(x[:4] == y[:4] for x, y in zip(fixed, [r for r in t if len(r) == 6])) for t in same_fixed),
        last_steps=[dict(instructions=r[1], ticks=r[2], core0=r[6][0], core1=r[6][1]) for r in step],
        state_files=[p.name for p in states],
        variants={n: dict(exit=exit_of('m38-crash-' + n)['exit_hex'], halt=halt_of('m38-crash-' + n))
                  for n in ('no-recall', 'no-shot', 'no-change', 'visible', 'control')},
        m37_vs_m38_same_drive={
            'm37-p1-hidden-ok': halt_of('m37-p1-hidden-ok'),
            'm38-plain-no-change': halt_of('m38-plain-no-change'),
            'm38-plain-no-change-b': halt_of('m38-plain-no-change-b'),
            'm38-plain-no-change-c': halt_of('m38-plain-no-change-c'),
            'm37-p3c-change-control-halt': halt_of('m37-p3c-change-control-halt'),
            'm38-crash-control': halt_of('m38-crash-control')},
    )
    OUT.write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ('crash',)}, indent=1)[:3000])


if __name__ == '__main__':
    main()
