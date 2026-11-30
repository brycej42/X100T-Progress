# SPDX-License-Identifier: GPL-2.0-or-later
"""Verify corpus exports independently of the exporter's exit status.

For each unit: receipt identity and status, table agreement, call-table resolution,
and a byte spot check of function entries against the hash-verified update. Reports
measurements; deciding whether they are sufficient stays with the reader.
"""
import csv
import hashlib
import json
from pathlib import Path
import random

from tools import firmware_registry as registry

from . import stock_image
from .stock_image import ROOT

CORPORA = ROOT / '.tools/corpus'
csv.field_size_limit(1 << 24)


def rows(path):
    with path.open(newline='') as file:
        return list(csv.DictReader(file, delimiter='\t'))


def hexes(values):
    return {int(value, 16) for value in values if value}


def verify_unit(directory, firmware_id, image=None):
    receipt = json.loads((directory / 'export.json').read_text())
    entry = registry.load(firmware_id)
    functions = rows(directory / 'functions.tsv')
    entries = hexes(row['entry'] for row in functions)
    files = list((directory / 'functions').iterdir()) if (directory / 'functions').exists() else []
    decompiled = rows(directory / 'decompilation.tsv') if (directory / 'decompilation.tsv').exists() else []
    calls = rows(directory / 'calls.tsv')
    xrefs = sum(1 for _ in (directory / 'xrefs.tsv').open(errors='replace')) - 1
    direct = [row for row in calls if row.get('target')]
    resolved = sum(int(row['target'], 16) in entries for row in direct)
    result = dict(unit=str(directory.relative_to(CORPORA)), status=receipt.get('status'),
                  firmware_matches=receipt.get('firmware_sha256') == entry['source']['sha256'],
                  ghidra=receipt.get('ghidra'), program=receipt.get('program'), functions=len(functions),
                  asm_files=sum(path.suffix == '.asm' for path in files),
                  c_files=sum(path.suffix == '.c' for path in files),
                  decompiled=len(decompiled), decompiled_ok=sum(row.get('status') == 'ok' for row in decompiled),
                  calls=len(calls), calls_with_target=len(direct), call_targets_are_functions=resolved, xrefs=xrefs)
    if image is not None:
        sample = random.Random(1).sample(sorted(entries), min(500, len(entries)))
        checked = [address for address in sample if image.has(address, 4)]
        matches = 0
        for address in checked:
            asm = (directory / 'functions' / f'{address:08x}.asm')
            forms = {image.read(address, 4)[::-1].hex(), image.read(address, 4).hex()}
            text = asm.read_text(errors='replace').lower().replace(' ', '')[:4000] if asm.exists() else ''
            matches += any(form in text for form in forms)
        result.update(byte_sample=len(checked), byte_sample_matches=matches)
    return result


def units(firmware_id):
    base = CORPORA / firmware_id
    found = [base]
    for group in ('overlays', 'raw'):
        if (base / group).exists():
            found += sorted(path for path in (base / group).iterdir() if (path / 'functions.tsv').exists())
    return found


def verify(firmware_id):
    image = stock_image.load(firmware_id)
    mapped = registry.verify(registry.load(firmware_id))
    report = dict(firmware=firmware_id, source_ok=mapped.get('source_ok'), mapped_ok=mapped.get('mapped_ok'),
                  source_sha256=hashlib.sha256(Path(stock_image.ROOT / stock_image.SOURCES[firmware_id][1]).read_bytes()).hexdigest(),
                  units=[verify_unit(path, firmware_id, image) for path in units(firmware_id)])
    return report


def main():
    import sys
    for firmware in sys.argv[1:]:
        report = verify(firmware)
        (Path(__file__).resolve().parents[2] / f'reports/corpus-verify-{firmware}.json').write_text(json.dumps(report, indent=1))
        print({key: value for key, value in report.items() if key != 'units'})
        for unit in report['units']:
            print(unit)


if __name__ == '__main__':
    main()
