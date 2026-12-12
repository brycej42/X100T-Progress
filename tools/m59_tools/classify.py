# SPDX-License-Identifier: GPL-2.0-or-later
"""M59: separate evidence classifications for the 65 inventory entries, without changing any status.

Reads reports/m58-prov/feature_inventory.generated.json (the sealed M58 inventory) and writes
reports/m59-prov/classification.json. Each entry keeps its M58 status and gains one value per class:

approved_emulator      verified / partial / none (from the status: EMULATOR VERIFIED, EMULATOR PARTIAL, otherwise none)
experimental_emulator  not exercised: the experimental emulator builds no X100T board (X100T_M59_EMULATOR_QUALIFICATION.md)
upstream_reported      the upstream revisions whose commit message reports X100T behavior bearing on the entry, else none
host_only              true for HOST ONLY entries
original_approximation true when the entry's records say the X100T model is original (algorithm equivalence not claimed)
static                 true when the entry rests on static analysis only (BLOCKED or NOT IMPLEMENTED with traced addresses)
physical               always 'not verified'

The requirements delta is written separately (reports/m59-prov/requirements_delta.json): none of the ten reconciled
revisions changes an X100T feature requirement.
Usage: python reports/m59_tools/classify.py"""
import json
from collections import Counter
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
SOURCE = DEV / 'reports/m58-prov/feature_inventory.generated.json'
OUT = DEV / 'reports/m59-prov'

# Upstream commit messages that report X100T behavior (X100T_M59_UPSTREAM_RECONCILIATION.md), by entry-name keyword.
UPSTREAM = {
    'movie': ['d71918a7 (itsties): browser camera movie stores DSCF0001.MOV and plays back',
              '056bef79 (itsties): wasm boot records a 3 s 60 fps movie with audio'],
    'wi-fi': ['e0fa9c3e (itsties): zero capability reply reaches WIRELESS COMMUNICATION',
              '056bef79 (itsties): MT5931 SDIO inputs, 136640-byte firmware download'],
    'focus': ['a098e639: one physical focus model for the X100T',
              '056bef79 (itsties): focus is the lens unit\'s first motor'],
}


def upstream_for(name):
    low = name.lower()
    hits = []
    for key, reports in UPSTREAM.items():
        if key in low:
            hits.extend(reports)
    return hits or None


def main():
    data = json.loads(SOURCE.read_text())
    rows = []
    for entry in data['features']:
        status = entry['status']
        records = json.dumps(entry.get('records') or {}) + ' ' + (entry.get('limitations') or '')
        rows.append(dict(
            name=entry['name'],
            status=status,
            approved_emulator={'EMULATOR VERIFIED': 'verified', 'EMULATOR PARTIAL': 'partial'}.get(status, 'none'),
            experimental_emulator='not exercised: no X100T board builds at upstream 98e18fef',
            upstream_reported=upstream_for(entry['name']),
            host_only=status == 'HOST ONLY',
            original_approximation='original' in records.lower() and status in ('EMULATOR VERIFIED', 'EMULATOR PARTIAL', 'HOST ONLY'),
            static=status in ('BLOCKED', 'NOT IMPLEMENTED'),
            physical='not verified',
        ))
    counts = Counter(r['status'] for r in rows)
    out = dict(schema='x100t-m59-classification-1', source=str(SOURCE.relative_to(DEV).as_posix()), total=len(rows),
               status_counts=dict(sorted(counts.items())),
               class_counts=dict(
                   approved_verified=sum(r['approved_emulator'] == 'verified' for r in rows),
                   approved_partial=sum(r['approved_emulator'] == 'partial' for r in rows),
                   experimental_verified=0,
                   upstream_reported=sum(bool(r['upstream_reported']) for r in rows),
                   host_only=sum(r['host_only'] for r in rows),
                   original_approximation=sum(r['original_approximation'] for r in rows),
                   static=sum(r['static'] for r in rows)),
               features=rows)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'classification.json').write_text(json.dumps(out, indent=1) + '\n')
    (OUT / 'requirements_delta.json').write_text(json.dumps(dict(
        schema='x100t-m59-requirements-delta-1',
        reconciled=['83aca760', 'a098e639', 'd71918a7', 'e0fa9c3e', '056bef79', 'ecc9fd7b', 'dd098eba', '99785570',
                    'a5fd7b50', 'c3241aab'],
        changed_requirements=[],
        note='the revisions change upstream emulator modeling (movie, Wi-Fi screen, lens, focus), not X100T feature '
             'requirements; see X100T_M59_UPSTREAM_RECONCILIATION.md'), indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'features'}, indent=1))


if __name__ == '__main__':
    main()
