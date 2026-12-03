# SPDX-License-Identifier: GPL-2.0-or-later
"""M54 host tier: the LIGHT LEAKS engine (mod/x100t_light_leaks.c) compiled for the host with AddressSanitizer and UBSan on
a synthetic plane, its still-pass wiring, the SET-UP navigation finding, and the recorded M54 evidence in
reports/m54-prov (X100T_M54_CREATIVE_EFFECTS.md, X100T_M54_NATIVE_MENU_RELIABILITY.md). No emulator run, no camera."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/leaks-host'
P = DEV / 'reports/m54-prov'
EVIDENCE = json.loads((P / 'm54.json').read_text())
SEEDS = (1, 0x1234abcd, 0xdeadbeef, 7, 99, 2024, 31337, 5)


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'leaks_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', f'-I{DEV / "mod"}', str(DEV / 'tests/host/leaks_host.c'),
                           str(DEV / 'mod/x100t_light_leaks.c'), '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def case(host, leaks, color, expired, mono, seed):
    done = subprocess.run([str(host), str(leaks), str(color), str(expired), str(mono), hex(seed)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    keys = ('leaks', 'lowest_dy', 'outside', 'changed', 'low_y', 'high_y', 'checksum')
    return dict(zip(keys, map(int, done.stdout.split())))


def test_off_changes_nothing(host):
    for seed in SEEDS:
        r = case(host, 0, 0, 0, 0, seed)
        assert r['leaks'] == 0 and r['changed'] == 0 and r['outside'] == 0


@pytest.mark.parametrize('color', (0, 1, 2))
@pytest.mark.parametrize('leaks', (1, 2))
def test_leaks_only_brighten_and_stay_in_the_window(host, leaks, color):
    counts = []
    for seed in SEEDS:
        r = case(host, leaks, color, 0, 0, seed)
        assert r['outside'] == 0                       # never outside the saved window, never the row padding
        assert r['lowest_dy'] >= 0                     # screen blend: Y never falls
        assert r['high_y'] <= 255 and r['low_y'] >= 0
        counts.append(r['leaks'])
    assert max(counts) <= (2 if leaks == 1 else 3) and any(counts)


def test_some_shots_have_no_leak_and_plans_vary(host):
    counts = [case(host, 2, 0, 0, 0, seed)['leaks'] for seed in range(1, 61)]
    assert 0 in counts and len(set(counts)) >= 3      # about one in six has none; one to three otherwise
    lit = [r for r in (case(host, 2, 0, 0, 0, seed) for seed in SEEDS) if r['leaks']]
    assert len(lit) >= 5 and len({r['checksum'] for r in lit}) == len(lit)    # every lit plan is its own


def test_deterministic_for_a_seed(host):
    assert case(host, 2, 2, 1, 0, 0x1234abcd) == case(host, 2, 2, 1, 0, 0x1234abcd)


def test_expired_touches_every_window_pixel_and_lifts_blacks(host):
    r = case(host, 0, 0, 1, 0, 3)
    assert r['outside'] == 0 and r['changed'] > 0.9 * (560 * 720 * 2)
    # The window's darkest input is Y 25 (the synthetic gradient); lift 3-14 and contrast 232-252/256 put it at 24-37.
    assert 24 <= r['low_y'] <= 37 and r['low_y'] != 25


def test_monochrome_keeps_chroma(host):
    mono, color = case(host, 2, 2, 1, 1, 11), case(host, 2, 2, 1, 0, 11)
    assert mono['checksum'] != color['checksum'] and mono['outside'] == 0


def test_still_pass_order_and_window():
    source = (DEV / 'mod/x100t_still_effects.c').read_text()
    assert source.index('halation(view, width, height, pitch);') < source.index('light_leaks(view, width, height, pitch, seed, request);')
    assert 'out_w = *(unsigned int *)(request + 0xa0), out_h = *(unsigned int *)(request + 0xa4)' in source
    assert "DEV / 'mod/x100t_light_leaks.c'" in (DEV / 'src/x100t_dev/still_effects.py').read_text()


@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


def test_navigation_numbering_recorded():
    nav = EVIDENCE['navigation']
    assert set(nav['column']) == {0, 1, 2, 3, 4, 5, 9, 10, 11}
    assert [nav['setup'][str(t)][0] for t in (1, 2, 3)] == [9, 10, 11]


def test_feature_inventory_classes_unchanged_from_m53():
    old = json.loads((DEV / 'reports/m53-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['milestone'] == 'M54' and new['total'] == 65 and new['counts'] == old['counts']
    assert {r['name']: r['status'] for r in new['features']} == {r['name']: r['status'] for r in old['features']}
    assert {r['name']: r['status'] for r in new['features']}['LIGHT LEAKS (incl. EXPIRED)'] == 'NOT IMPLEMENTED'
