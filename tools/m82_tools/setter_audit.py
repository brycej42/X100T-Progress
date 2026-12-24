# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track D (X100T_M82_SETTER_AUDIT.md): compare upstream a private upstream change's reviewed ui_input setter pairs (c7d37600,
decomp/firmwares/x100t-111/mod-pairs-reviewed.tsv, read from a local copy) with this workspace's bindings, and decide
each pair independently by the stock trace name each setter prints (x100t_dev.input_setters), in both firmwares.

    python reports/m82_tools/setter_audit.py PAIRS.tsv BASE_PAIRS.tsv OUT.json"""
import csv
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import input_setters, stock_image  # noqa: E402


def pairs(path):
    with open(path, newline='', encoding='utf-8') as f:
        return {r['name']: r for r in csv.DictReader(f, delimiter='\t') if r['name'].startswith('ui_input_set_')}


def main(new, base, out):
    target, reference = stock_image.load('x100t-111'), stock_image.load('x70-110')
    located = input_setters.scan(target)
    ours = {k: int(v, 16) for k, v in json.loads((DEV / 'overlay/x100t-111.local.json').read_text())['symbol_overrides'].items()
            if k.startswith('ui_input_set_')}
    corrections = {r['symbol']: r for r in json.loads((DEV / 'reports/input-setter-corrections.json').read_text())}
    upstream, before = pairs(new), pairs(base)
    rows = []
    for name in sorted(set(upstream) | set(ours)):
        u = upstream.get(name)
        x70 = int(u['x70_address'], 16) if u else None
        theirs = int(u['other_address'], 16) if u else None
        wanted = input_setters.decode(reference, x70) if x70 is not None else None
        got = input_setters.decode(target, theirs) if theirs is not None else None
        unique = located.get(wanted.trace, []) if wanted else []
        mine = ours.get(name)
        rows.append(dict(
            name=name, x70=hex(x70) if x70 is not None else None, upstream=hex(theirs) if theirs is not None else None,
            upstream_new=name not in before, ours=hex(mine) if mine is not None else None,
            x70_trace=wanted.trace if wanted else None, upstream_trace=got.trace if got else None,
            trace_unique=hex(unique[0].address) if len(unique) == 1 else None, candidates=len(unique),
            upstream_verified=bool(wanted and got and wanted.trace == got.trace and len(unique) == 1),
            ours_agrees=(mine == theirs) if mine is not None and theirs is not None else None,
            m40_correction=corrections.get(name, {}).get('status')))
    Path(out).write_text(json.dumps(rows, indent=1))
    print(len(rows), 'setters;', sum(r['upstream_verified'] for r in rows), 'upstream pairs verified by trace;',
          sum(r['upstream_new'] for r in rows if r['upstream']), 'new in a private upstream change;',
          sum(r['ours_agrees'] is True for r in rows), 'of', sum(r['ours'] is not None for r in rows), 'of ours agree;',
          [r['name'] for r in rows if r['ours_agrees'] is False or (r['upstream'] and not r['upstream_verified'])])


if __name__ == '__main__':
    main(*sys.argv[1:])
