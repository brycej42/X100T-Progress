# SPDX-License-Identifier: GPL-2.0-or-later
"""Run Jake's mod target location for X100T without publishing it.

Calls mod_target_cache.collect() with a local index and cache. publish(), which
writes facts.json and decomp/mods/targets, is never called, and requirements come
from the recorded facts, so no mod is compiled. A hash guard fails the run if either
tracked file changes. Output stays in reports/mod-target-generated.
"""
import argparse
import hashlib
import json
from pathlib import Path

from tools.bringup import mod_target, mod_target_cache
from tools import corpus

from .stock_image import ROOT

HERE = Path(__file__).resolve().parents[2]
OUTPUT = HERE / 'reports/mod-target-generated'
INDEX = HERE / 'index/families.sqlite'
GUARDED = (ROOT / 'firmware/x100t/1.11/facts.json', ROOT / 'decomp/mods/targets/x100t-111.json')
FIRMWARE = 'x100t-111'


def digests():
    return [hashlib.sha256(path.read_bytes()).hexdigest() for path in GUARDED]


def run(index_path=INDEX):
    before = digests()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    mod_target.BUILD = OUTPUT / 'build'
    facts = json.loads(GUARDED[0].read_text())['facts']
    needs = facts['mod_requirements']['value']
    generation = mod_target_cache.index_generation(index_path)
    hashes = mod_target_cache.source_hashes(ROOT)
    inputs = mod_target_cache.inputs_for(FIRMWARE, generation, hashes=hashes)
    cache = mod_target_cache.ResultCache(OUTPUT / 'cache', inputs,
                                         validate=mod_target_cache.InputGuard(ROOT, inputs, index_path))
    index = mod_target_cache.LazyIndex(lambda: corpus.open_index(index_path))
    _entry, values, diagnostic = mod_target_cache.collect(FIRMWARE, index, needs, cache)
    if digests() != before:
        raise RuntimeError('A tracked target file changed')
    (OUTPUT / 'values.json').write_text(json.dumps(values, indent=1, default=str))
    (OUTPUT / 'diagnostics.json').write_text(json.dumps(diagnostic, indent=1, default=str)[:20_000_000])
    located = values['mod_symbols']['value']
    return dict(symbols=len(located['symbols']), unresolved=len(located['unresolved']),
                memory=values['mod_memory']['value'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', type=Path, default=INDEX)
    print(json.dumps(run(parser.parse_args().index), indent=1)[:1500])


if __name__ == '__main__':
    main()
