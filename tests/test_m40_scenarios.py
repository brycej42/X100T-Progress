# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 replay tier: the identity-checked runs (stock and mod power-offs launched from a stripped environment through
x100t-run.sh) and the crash removal variants, all on the approved fork with the identity in each run.json and each launch
record. No camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m40-prov'
FORK = 'bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8'


def run(name):
    return json.loads((RUNS / name / 'run.json').read_text())


@pytest.mark.parametrize('name,second', [('m40-identity-stock-poweroff', 117), ('m40-identity-mod-poweroff', 106)])
def test_power_off_completes_on_the_verified_fork(name, second):
    r = run(name)
    assert r['failure'] is None and r['halt']['kind'] == 'supply-off' and r['halt']['second'] == second
    assert r['emulator']['sha256'] == FORK and r['emulator']['path'].endswith(r'fork\fujimod\bindings\python\python\fujimod\_native.pyd')


def test_stock_identity_run_had_no_mod():
    assert run('m40-identity-stock-poweroff')['arguments']['control'] == 'True'


@pytest.mark.parametrize('name', ['full', 'visible'])
def test_crash_needs_change_recall_and_shot_not_a_hidden_film(name):
    assert json.loads((RUNS / ('m40-crash-%s.exit' % name)).read_text())['exit_hex'] == '0xc0000005'
    assert (RUNS / ('m40-crash-%s' % name) / 'poweroff-candidate.bin').stat().st_size == 0x130000


@pytest.mark.parametrize('name', ['no-recall', 'no-shot', 'no-change', 'control'])
def test_each_removal_completes(name):
    assert json.loads((RUNS / ('m40-crash-%s.exit' % name)).read_text())['exit_code'] == 0
    r = run('m40-crash-' + name)
    assert r['halt']['kind'] == 'supply-off' and r['emulator']['sha256'] == FORK


def test_mod_state_at_power_off_does_not_separate_crash_from_completion():
    d = json.loads((PROV / 'crash_state_diff.json').read_text())
    assert d['separating_words'] == 0 and d['ok_runs'] == ['m40-crash-no-recall', 'm40-crash-no-shot', 'm40-crash-no-change']


def test_every_m40_launch_record_names_the_fork():
    records = [json.loads(p.read_text()) for p in (DEV / 'reports/launch-log').glob('*.json')]
    crash = [r for r in records if any('crash_probe.py' in a for a in r['arguments']) and r.get('status') == 'finished']
    assert len(crash) >= 6 and all(r['emulator']['sha256'] == FORK for r in records)
