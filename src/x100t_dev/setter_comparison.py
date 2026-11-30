# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare recorded and corrected X100T setters on bounds, instructions and callers.

Caller evidence is independent of the trace string. Setter callers are large dispatchers
with no unique shape pair, so each X70 caller is profiled by its paired callees and compared
with the callers of each X100T address. Pairs are candidates: this supports, not proves.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

from . import input_setters, stock_image
from .stock_image import ROOT

CORPUS = ROOT / '.tools/corpus'
REPORTS = Path(__file__).resolve().parents[2] / 'reports'
csv.field_size_limit(1 << 24)


class Calls:
    def __init__(self, firmware):
        base = CORPUS / firmware
        self.bounds = {}
        with (base / 'functions.tsv').open(newline='') as file:
            for row in csv.DictReader(file, delimiter='\t'):
                self.bounds[int(row['entry'], 16)] = int(row['end'], 16)
        self.callers = defaultdict(set)
        self.callees = defaultdict(set)
        with (base / 'calls.tsv').open(newline='') as file:
            for row in csv.DictReader(file, delimiter='\t'):
                if row['target'] and row['caller']:
                    self.callers[int(row['target'], 16)].add(int(row['caller'], 16))
                    self.callees[int(row['caller'], 16)].add(int(row['target'], 16))

    def describe(self, address):
        if address is None:
            return None
        end = self.bounds.get(address)
        return dict(entry=hex(address), end=hex(end) if end else None, bytes=end - address + 1 if end else None,
                    callers=sorted(hex(item) for item in self.callers[address]))


def evidence(image, address):
    setter = input_setters.decode(image, address) if address else None
    if setter is None:
        return None
    return dict(trace=setter.trace, base=hex(setter.base), offset=setter.offset, resolver=hex(setter.name_resolver))


def similarity(mapped_callees, x100t, address):
    """Best callee overlap between one X70 caller and the callers of an X100T address."""
    best = 0.0
    for caller in x100t.callers[address]:
        callees = x100t.callees[caller]
        if mapped_callees and callees:
            best = max(best, len(mapped_callees & callees) / len(mapped_callees))
    return best


def caller_vote(x70_callers, x70, pairs, recorded, corrected, x100t):
    """Do callers of each X100T address resemble the X70 setter's callers?"""
    profiles = []
    for caller in x70_callers:
        mapped = {int(pairs[hex(item)]['x100t'], 16) for item in x70.callees[caller] if hex(item) in pairs}
        if len(mapped) >= 3:
            profiles.append(mapped)
    score = lambda address: round(sum(similarity(item, x100t, address) for item in profiles) / len(profiles), 3)         if profiles and address else None
    return dict(x70_callers=len(x70_callers), profiled=len(profiles), recorded_callers=len(x100t.callers[recorded]),
                corrected_callers=len(x100t.callers[corrected]) if corrected else None,
                recorded_score=score(recorded), corrected_score=score(corrected))


def confidence(row):
    vote = row['caller_vote']
    if row['corrected'] is None:
        return 'Medium: no X100T trace string'
    if not vote['profiled']:
        return 'High on trace; no caller evidence'
    if vote['corrected_score'] > vote['recorded_score']:
        return 'High: trace and callers agree'
    if vote['corrected_score'] == vote['recorded_score']:
        return 'High on trace; callers inconclusive'
    return 'Review: callers favor the recorded address'


def build():
    x100t_image, x70_image = stock_image.load('x100t-111'), stock_image.load('x70-110')
    x100t, x70 = Calls('x100t-111'), Calls('x70-110')
    pairs = json.loads((REPORTS / 'function-map.json').read_text())['pairs']
    symbols = json.loads((ROOT / 'firmware/x100t/1.11/facts.json').read_text())['facts']['mod_symbols']['value']['symbols']
    rows = []
    for item in input_setters.audit(x100t_image, x70_image, symbols):
        if item['status'] != 'wrong':
            continue
        reference = symbols[item['symbol']]['reference_address']
        row = dict(symbol=item['symbol'], grade=item['grade'], x70=x70.describe(reference), x70_code=evidence(x70_image, reference),
                   recorded=x100t.describe(item['recorded']), recorded_code=evidence(x100t_image, item['recorded']),
                   corrected=x100t.describe(item['correct']), corrected_code=evidence(x100t_image, item['correct']))
        row['caller_vote'] = caller_vote(x70.callers[reference], x70, pairs, item['recorded'], item['correct'], x100t)
        row['confidence'] = confidence(row)
        rows.append(row)
    (REPORTS / 'setter-comparison.json').write_text(json.dumps(rows, indent=1))
    return rows


def main():
    for row in build():
        vote = row['caller_vote']
        print(row['symbol'].replace('ui_input_set_', '').ljust(26), row['recorded']['entry'], '->',
              (row['corrected'] or {}).get('entry'), vote, row['confidence'])


if __name__ == '__main__':
    main()
