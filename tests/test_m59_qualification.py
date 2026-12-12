# SPDX-License-Identifier: GPL-2.0-or-later
"""M59 host tier: emulator qualification, blocker reproducers and framing traces (X100T_M59_*.md).

Reads recorded evidence only (reports/m59-prov, reports/custom-run/m59-*); the one code change of M59, the BURST drive
token of still_effects, is checked with stand-ins for the contact and hold functions. No emulator run, no camera."""
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import still_effects  # noqa: E402
from x100t_dev.shutter_probe import PRESSED, RELEASED, S1, S2  # noqa: E402

PROV = DEV / 'reports/m59-prov'
RUNS = DEV / 'reports/custom-run'
APPROVED_SHA = 'bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8'
BOUND = 'SD write exceeds sparse allocation bound'


def run(name):
    return json.loads((RUNS / name / 'run.json').read_text())


def test_burst_token_presses_and_holds_in_order(monkeypatch):
    events = []
    monkeypatch.setattr(still_effects, 'contact', lambda rec, which, state: events.append(('contact', which, state)))
    monkeypatch.setattr(still_effects, 'hold', lambda board, seconds: events.append(('hold', seconds)))

    class Rec:
        board = object()

    still_effects.drive(Rec(), None, {}, 'BURST2')
    assert events == [('contact', S1, PRESSED), ('hold', 2.5), ('contact', S2, PRESSED), ('hold', 2.0),
                      ('contact', S2, RELEASED), ('contact', S1, RELEASED), ('hold', 14)]


def test_classification_keeps_the_inventory_and_adds_separate_classes():
    data = json.loads((PROV / 'classification.json').read_text())
    source = json.loads((DEV / data['source']).read_text())
    assert data['total'] == len(source['features']) == 65
    assert data['status_counts'] == dict(sorted(Counter(f['status'] for f in source['features']).items()))
    assert data['status_counts'] == {'BLOCKED': 15, 'EMULATOR PARTIAL': 7, 'EMULATOR VERIFIED': 13, 'HOST ONLY': 3,
                                     'NOT IMPLEMENTED': 27}
    assert data['class_counts']['experimental_verified'] == 0
    assert all(r['physical'] == 'not verified' for r in data['features'])
    assert all(r['experimental_emulator'].startswith('not exercised') for r in data['features'])
    assert [r['name'] for r in data['features']] == [f['name'] for f in source['features']]


def test_requirements_delta_is_separate_and_empty():
    delta = json.loads((PROV / 'requirements_delta.json').read_text())
    assert len(delta['reconciled']) == 10 and delta['changed_requirements'] == []


def test_stock_raw_card_restart_is_refused_by_the_card_model():
    shot = run('m59-b-rawrestart2-a')
    assert shot['failure'] is None and shot['save_point'] == 'after stock power-off'
    assert shot['arguments']['control'] == 'True'
    assert [r['path'] for r in shot['rafs']] == ['C:/DCIM/100_FUJI/DSCF0001.RAF']
    assert [p['path'] for p in shot['photos']] == ['C:/DCIM/100_FUJI/DSCF0001.JPG']
    restart = run('m59-b-rawrestart2-b')
    assert restart['failure'] == 'NativeError: ' + BOUND
    assert restart['arguments']['control'] == 'True'


def test_stock_jpeg_card_restart_control_succeeds():
    restart = run('m59-b-rawrestart-b')
    assert restart['failure'] is None
    assert [p['path'] for p in restart['photos']] == ['C:/DCIM/100_FUJI/DSCF0001.JPG', 'C:/DCIM/100_FUJI/DSCF0002.JPG']


def test_stock_movie_is_refused_at_the_scaler_as_in_m37():
    out = (PROV / 'blockers/movie-fn1.out').read_text()
    assert out.startswith('NativeError: scaler zero-chroma validity tags are unsupported')
    assert "'pc': '0x9398a4'" in out and "'zero_pairs': 146880" in out


def test_framing_grid_routines_do_not_run_in_rec():
    logs = run('m59-f-grid-calls')['call_logs']
    assert len(logs) == 1
    entries = {k.split()[0] for k in logs[0]['calls']}
    assert entries == {'0x19ac3ec'}
    assert sum(logs[0]['calls'].values()) == 94


@pytest.mark.parametrize('name', ['m59-q-stock-jpeg', 'm59-b-rawrestart2-a', 'm59-b-rawrestart2-b', 'm59-f-grid-calls',
                                  'm59-b-drive-menu', 'm59-b-burst-cl2'])
def test_m59_runs_used_the_approved_emulator(name):
    assert run(name)['runtime']['emulator']['sha256'] == APPROVED_SHA


def test_stock_jpeg_shot_is_full_size():
    shot = run('m59-q-stock-jpeg')
    assert shot['failure'] is None
    assert [(p['width'], p['height']) for p in shot['photos']] == [(4896, 3264)]


def test_experimental_identity_and_blocker_are_recorded():
    identity = json.loads((PROV / 'experimental/identity.json').read_text())
    assert identity['upstream']['head'] == '98e18fef3ba438b17f2c9bde06bc032f284059a9'
    assert identity['binaries']['pkg/fujimod/_native.pyd']['sha256'] == \
        '8d1bc5c0ee6d56647ade2d9665517358c87ed83c8c74b952bdbde349dcb75152'
    assert APPROVED_SHA not in json.dumps(identity['binaries'])
    blocker = (PROV / 'experimental/qual_BLOCKER.md').read_text()
    assert "expected i64" in blocker and 'selected firmware has no observation facts' in blocker
    for name, digest in identity['copied'].items():
        import hashlib
        assert hashlib.sha256((PROV / 'experimental' / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize('name', ['m59-b-burst-cl2', 'm59-b-burst-cl3'])
def test_stock_cl_burst_saves_nothing_and_raises_nothing(name):
    shot = run(name)
    assert shot['arguments']['control'] == 'True' and shot['arguments']['shots'] == '0'
    assert shot['continuous_word'] == 1
    assert shot['failure'] is None
    assert shot['card_tree']['entries'] == [] and not shot.get('photos')
