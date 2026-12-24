# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 (from M80): classify every difference between a regression's freeze snapshots (freeze-before.json / freeze-after.json, M38
form) into explicit categories, each with the test that writes it and the immutable inputs it is built from. Nothing
is excluded by directory: a difference no rule names is UNEXPECTED, and so is a change to any immutable input.

Categories:
  IMMUTABLE INPUT          adapted/, experimental/, mod/, src/, tests/, records/, top-level files, reports/m*-prov, reports/m*_tools,
                           reports/custom-run (M75's input scope); any difference here is a mutation
  GENERATED TEST OUTPUT    host-harness executables and objects compiled by a named test from tests/host/*.c;
                           rebuilt every run, consumed only inside that run
  GENERATED TEST FIXTURE   per-call parser input written by the parser-host tests before each parse; M81's raf-host blocks
  TEMPORARY WORKING FILE   film_menu.WORK = reports/film-ui/thunks/<pid>/ (one directory per process id)
  RUN OUTPUT               the regression's own output directory
  UNEXPECTED               anything else

    python reports/m81_tools/freeze_categories.py RUN_DIR [OUT.json]"""
import json
import re
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
HOSTS = {  # build directory: (writing test, harness sources)
    'borders-host': ('tests/test_m56_borders.py', 'tests/host/borders_host.c'),
    'clarity-host': ('tests/test_m48_clarity_host.py', 'tests/host/clarity_host.c tests/host/clarity_m47_reference.c'),
    'leaks-host': ('tests/test_m54_leaks.py', 'tests/host/leaks_host.c'),
    'mono-host': ('tests/test_m64_mono_color.py', 'tests/host/mono_host.c'),
    'negative-host': ('tests/test_m58_negative.py', 'tests/host/negative_host.c'),
    'parser-host-m25': ('tests/test_m25_recipe_editor.py', 'tests/host/parser_host.c'),
    'parser-host': ('tests/test_parser_host.py, tests/test_card_discovery.py, tests/test_m79_vignette_native.py', 'tests/host/parser_host.c'),
    'quality-host': ('tests/test_m58_quality.py', 'mod/x100t_fx_settings.c tests/test_m58_quality.py'),
    'raw-host': ('tests/test_m65_raw_conversion.py', 'tests/host/raw_host.c'),
    'settings-host-m66': ('tests/test_m66_setting_control.py', 'tests/host/settings_host.c'),
    'settings-host': ('tests/test_m57_settings.py', 'tests/host/settings_host.c'),
    'stamp-host': ('tests/test_m57_stamp.py', 'tests/host/stamp_host.c'),
    'tone-host-m72': ('tests/test_m72_half_step_tone.py', 'tests/host/tone_host.c'),
    'playback-host': ('tests/test_m80_playback.py, tests/test_m81_playback.py', 'tests/host/playback_host.c mod/x100t_playback.c'),
    'raf-host': ('tests/test_m81_raf_geometry.py', 'tests/host/raf_host.c mod/x100t_raf_geometry.c'),
    'vignette-host': ('tests/test_m78_vignette.py', 'tests/host/vignette_host.c adapted/upstream-m78/tone-effects/tone_fx.c'),
}
IMMUTABLE = re.compile(r'^(?:[^/]+|(?:adapted|experimental|mod|records|src|tests)/.*|reports/(?:m\d+-prov|m\d+_tools|custom-run)/.*)$')


def classify(path, run_prefix):
    if path.startswith(run_prefix):
        return 'RUN OUTPUT', None
    if IMMUTABLE.match(path):
        return 'IMMUTABLE INPUT', None
    m = re.match(r'^reports/([a-z0-9-]+-host(?:-m\d+)?)/([^/]+)$', path)
    if m and m.group(1) in HOSTS:
        test, source = HOSTS[m.group(1)]
        if m.group(2).endswith(('.exe', '.o')):
            return 'GENERATED TEST OUTPUT', dict(writer=test, inputs=source)
        if m.group(2).endswith('.jsn'):
            return 'GENERATED TEST FIXTURE', dict(writer=test, inputs='written by the test before each parse')
        if m.group(1) == 'raf-host' and m.group(2).endswith(('.in', '.out')):   # M81: synthetic record blocks and results
            return 'GENERATED TEST FIXTURE', dict(writer=test, inputs='written by the test for each case')
    if re.match(r'^reports/film-ui/thunks/\d+/text\.(?:S|bin|elf|ld|o)$', path):
        return 'TEMPORARY WORKING FILE', dict(writer='src/x100t_dev/film_menu.py (WORK, per process id)', inputs='film menu thunks')
    return 'UNEXPECTED', None


def main(run, out=None):
    run = Path(run)
    a = json.loads((run / 'freeze-before.json').read_text())
    b = json.loads((run / 'freeze-after.json').read_text())
    prefix = run.resolve().relative_to(DEV).as_posix().rstrip('/') + '/'
    rows = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) == b.get(k):
            continue
        cat, info = classify(k, prefix)
        rows.append(dict(path=k, change='added' if k not in a else 'removed' if k not in b else 'rewritten', category=cat, **(info or {})))
    counts = {}
    for r in rows:
        counts[r['category']] = counts.get(r['category'], 0) + 1
    inputs = sum(1 for k in a if IMMUTABLE.match(k) and not k.startswith(prefix))
    sources = sorted({s for r in rows if r['category'] == 'GENERATED TEST OUTPUT' for s in r['inputs'].split()})
    unchanged = {s: a.get(s) == b.get(s) and s in a for s in sources}
    result = dict(run=prefix, immutable_inputs=inputs, counts=counts, harness_sources_unchanged=unchanged,
                  mutations=counts.get('IMMUTABLE INPUT', 0), unexpected=counts.get('UNEXPECTED', 0), rows=rows)
    text = json.dumps(result, indent=1)
    if out:
        Path(out).write_text(text)
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}, indent=1))
    return result


if __name__ == '__main__':
    main(*sys.argv[1:])
