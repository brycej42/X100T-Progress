# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 replay tier: the power-off refusal and its cause (the bus1 matrix on the workspace emulator, the M37-harness pair,
the fork confirmations), the crash on the fork, and the M38 icon fix re-verified on the fork emulator. No camera."""
import importlib.util
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
FORK, WORKSPACE = 'bd5b709ef091c25e', 'e9d6c57f1e92b5ee'
REFUSAL = 'unmodeled MMIO write4 at 0xfff85044, CPU0 PC=0x94abc0 value=0x14: Unknown bus1 transmit 0x14 in phase awaiting-address'


def events(name):
    return [json.loads(line) for line in (RUNS / (name + '.events.jsonl')).read_text().splitlines()]


def halt(name):
    return json.loads((RUNS / name / 'run.json').read_text())['halt']


MATRIX = ['stock-fresh-boot', 'stock-saved-boot', 'mod-fresh-boot', 'mod-saved-boot', 'stock-saved-menu', 'stock-saved-shot',
          'stock-saved-recall', 'mod-saved-recall-shot', 'stock-fresh-boot-trace']


@pytest.mark.parametrize('name', MATRIX)
def test_workspace_emulator_refuses_every_power_off_at_device_0x0a(name):
    h = halt('m39-bus1-' + name)
    assert h['kind'] == 'refused' and h['message'].startswith(REFUSAL[:60])
    writes = [e for e in events('m39-bus1-' + name) if e['e'] == 'address' and e['channel'] == 1 and e['byte'] == '0x14']
    assert len(writes) == 1


def test_refusal_path_backtrace():
    ev = events('m39-bus1-stock-fresh-boot-trace')
    w = [e for e in ev if e.get('backtrace')]
    assert len(w) == 1 and w[0]['backtrace'][:4] == ['0x960940', '0x961060', '0x96079c', '0x11df610']
    assert [e for e in ev if e['e'] == 'device-0x0a-register-0x0c'] == [
        dict(e='device-0x0a-register-0x0c', i=11973656100, t=1463944841, core=0, lr='0x961060', flag=1)]


def test_m37_harness_is_ruled_out():
    a, b, m37 = halt('m39-pair-m37-harness'), halt('m39-pair-current-harness'), halt('m37-p3c-change-control-halt')
    assert a['kind'] == b['kind'] == 'refused' and m37['kind'] == 'supply-off'
    assert a['modes'] == b['modes'] == m37['modes']                     # identical through second 105
    assert 'x100t-m37src' in (RUNS / 'm39-pair-m37-harness.log').read_text().splitlines()[0]


def test_fork_emulator_completes_the_same_power_off():
    fork = events('m39-bus1-fork-stock-fresh-boot')
    work = events('m39-bus1-stock-fresh-boot-trace')
    assert fork[0]['sha256'].startswith(FORK)
    assert halt('m39-bus1-fork-stock-fresh-boot')['kind'] == 'supply-off'
    same = lambda ev: [(e['i'], e['byte']) for e in ev if e['e'] == 'address' and e['channel'] == 1]
    assert same(fork) == same(work) == [(11973658774, '0x14')]          # the same write, accepted by the fork
    mod = events('m39-bus1-fork-mod-saved-recall-shot')
    assert mod[0]['sha256'].startswith(FORK) and halt('m39-bus1-fork-mod-saved-recall-shot')['kind'] == 'supply-off'


def test_crash_reproduces_on_the_fork_identically():
    assert json.loads((RUNS / 'm39-fork-crash-full.exit').read_text())['exit_hex'] == '0xc0000005'
    fork = [json.loads(l) for l in (RUNS / 'm39-fork-crash-full.trace.jsonl').read_text().splitlines()]
    work = [json.loads(l) for l in (RUNS / 'm38-crash-fixed-full.trace.jsonl').read_text().splitlines()]
    assert len(fork) == len(work) and all(a[:4] == b[:4] for a, b in zip(fork, work))
    assert fork[-1][1] == 21061150000 and fork[-1][0] == 39                 # second 39; the bus1 access comes at 105+
    assert {tuple(r[4][:3]) for r in fork} == {(0, 0, 0)} and not any(r[5][1] for r in fork)
    assert json.loads((RUNS / 'm39-fork-crash-full.trace.integrity.json').read_text())['text_equal_to_build']


# ---------------- the M38 icon fix on the fork emulator ----------------
def m38():
    spec = importlib.util.spec_from_file_location('m38s', DEV / 'tests/test_m38_scenarios.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ICON_SCENARIOS = ['hidden-velvia-ok', 'hidden-velvia-cancel', 'visible-velvia', 'hidden-velvia-change-save',
                  'hidden-velvia-restart', 'hidden-provia', 'all-hidden', 'hidden-202-c7', 'visible-202-c7']


@pytest.fixture(scope='module')
def icons():
    """M38's helpers, and each film's own icon from the M38 runs where it is visible (as M38's fixture computes it)."""
    m = m38()
    canonical = {}
    for name in ('visible-velvia', 'visible-202-c7', 'hidden-velvia-change-save'):
        for slots, _ in m.windows(m.run(name, 'm38-pre-')):
            for value, icon in slots.values():
                if not (name == 'hidden-velvia-change-save' and value == m.VELVIA):
                    assert canonical.setdefault(value, icon) == icon
    return m, canonical


@pytest.mark.parametrize('name', ICON_SCENARIOS)
def test_icon_fix_holds_on_the_fork(name, icons):
    m, canonical = icons
    m.check(m.run(name, 'm39-fork-'), canonical)


def test_missing_card_film_gets_no_icon_on_the_fork(icons):
    m, canonical = icons
    r = m.run('invalid-202-c7', 'm39-fork-')
    assert m.windows(r)[0][0][6] == (26, 0)
    m.check(r, canonical, expect_none={26})


def test_fork_icon_runs_match_the_workspace_icon_runs(icons):
    m, _ = icons
    for name in ICON_SCENARIOS + ['invalid-202-c7']:
        assert m.windows(m.run(name, 'm39-fork-')) == m.windows(m.run(name, 'm38-'))
        assert m.run(name, 'm39-fork-')['pickers'] == m.run(name, 'm38-')['pickers']
