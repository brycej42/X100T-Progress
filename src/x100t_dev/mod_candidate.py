# SPDX-License-Identifier: GPL-2.0-or-later
"""Local X100T mod target candidate and its independent validation.

Inputs are read only. Output stays in reports/mod-target-candidate. Nothing here
builds a mod, patches firmware or writes a tracked file. Regions are observations
from one emulated session and do not make any memory safe: NO SAFE REGION VERIFIED.
"""
import csv
import json
from collections import Counter
from pathlib import Path

from . import input_setters, stock_image
from .stock_image import ROOT

CORPUS = ROOT / '.tools/corpus/x100t-111'
OUTPUT = Path(__file__).resolve().parents[2] / 'reports/mod-target-candidate'
UNITS = ('functions.tsv', 'overlays/overlay48/functions.tsv', 'overlays/overlay4a/functions.tsv',
         'overlays/overlay4b/functions.tsv', 'raw/kernel0/functions.tsv', 'raw/kernel1/functions.tsv')


def entries():
    found = set()
    for unit in UNITS:
        path = CORPUS / unit
        if path.exists():
            with path.open() as file:
                found |= {int(row['entry'], 16) for row in csv.DictReader(file, delimiter='\t')}
    return found


def classify(symbols, known, shape_pairs, setter_rows):
    """One verdict per recorded function symbol, strongest evidence first."""
    setters = {row['symbol']: row for row in setter_rows}
    rows = {}
    for name, symbol in symbols.items():
        if symbol.get('kind') != 'function':
            continue
        address, reference = symbol['address'], symbol.get('reference_address')
        pair = shape_pairs.get(hex(reference)) if reference is not None else None
        if name in setters:
            setter = setters[name]
            verdict = 'trace-verified' if setter['status'] == 'ok' else \
                'trace-corrected' if setter['correct'] else 'trace-wrong-no-counterpart'
            address = setter['correct'] or address
        elif address not in known:
            verdict = 'not-a-corpus-entry'
        elif pair is None:
            verdict = 'no-independent-pair'
        elif int(pair['x100t'], 16) == address:
            verdict = 'shape-agrees'
        else:
            verdict = 'shape-conflict'
        rows[name] = dict(recorded=hex(symbol['address']), candidate=hex(address), grade=symbol.get('grade'),
                          verdict=verdict, shape_pair=pair['x100t'] if pair else None)
    return rows


def placement(facts, image):
    """Declared mod regions against loaded units and declared BSS clears."""
    memory = facts['mod_memory']['value']
    rows = []
    for region in memory['regions']:
        begin, end = region['address'], region['address'] + region['size']
        overlaps = [hex(unit.address) for unit in image.regions
                    if begin < unit.address + len(unit.data) and unit.address < end]
        clears = [item for item in memory['bss_clears'] if begin < item['end'] and item['start'] < end]
        rows.append(dict(begin=hex(begin), end=hex(end), size=region['size'], overlaps_loaded_units=overlaps,
                         overlaps_bss=clears))
    return rows


def build():
    facts = json.loads((ROOT / 'firmware/x100t/1.11/facts.json').read_text())['facts']
    target = json.loads((ROOT / 'decomp/mods/targets/x100t-111.json').read_text())
    x100t, x70 = stock_image.load('x100t-111'), stock_image.load('x70-110')
    data = json.loads((OUTPUT.parent / 'mod-target-generated/values.json').read_text())['mod_symbols']['value']
    shape = json.loads((OUTPUT.parent / 'function-map.json').read_text())['pairs']
    setters = input_setters.audit(x100t, x70, data['symbols'])
    verdicts = classify(data['symbols'], entries(), shape, setters)
    candidate = dict(target, status='LOCAL CANDIDATE: not for build or installation',
                     symbol_overrides={name: row['candidate'] for name, row in verdicts.items()
                                       if row['verdict'] == 'trace-corrected'},
                     rejected_symbols=sorted(name for name, row in verdicts.items()
                                             if row['verdict'] in ('trace-wrong-no-counterpart', 'shape-conflict',
                                                                   'not-a-corpus-entry')))
    report = dict(function_symbols=len(verdicts), data_symbols=sum(v.get('kind') == 'data' for v in data['symbols'].values()),
                  unresolved=len(data['unresolved']), verdicts=Counter(row['verdict'] for row in verdicts.values()),
                  grades_by_verdict={verdict: Counter(row['grade'] for row in verdicts.values() if row['verdict'] == verdict)
                                     for verdict in {row['verdict'] for row in verdicts.values()}},
                  placement=placement(facts, x100t), symbols=verdicts, unresolved_names=sorted(data['unresolved']))
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / 'x100t-111.candidate.json').write_text(json.dumps(candidate, indent=1))
    (OUTPUT / 'validation.json').write_text(json.dumps(report, indent=1))
    return report


def main():
    report = build()
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('symbols', 'unresolved_names')}, indent=1)[:2400])


if __name__ == '__main__':
    main()
