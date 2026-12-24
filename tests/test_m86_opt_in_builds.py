# SPDX-License-Identifier: GPL-2.0-or-later
"""M86: the build switches (framing, playback film icons, photo record, custom bracket) and their stock call sites. Plans were recorded
by reports/m86_tools/plans.py; the default plan was recorded before and after M86's last source change."""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
PROV = DEV / 'reports/m86-prov'
sys.path.insert(0, str(DEV / 'src'))
SIZES = {'default': 306428, 'default-check': 306428, 'framing': 306988, 'icons': 306664, 'photo': 306780, 'oz': 303704, 'oz-framing': 304264,
         'm86': 307576, 'unset': 307576, 'bracket': 308740, 'm86-oz': 304820}
REGION = 327680


def plan(name):
    path = PROV / f'plan-m86-{name}'
    if not (path / 'plan.json').exists():
        pytest.skip(f'plan-m86-{name} not recorded')
    return path


@pytest.mark.parametrize('name', sorted(SIZES))
def test_image_sizes_fit_the_unchanged_region(name):
    log = plan(name).with_suffix('.log').read_text(errors='replace').strip().splitlines()
    size = next(json.loads(line)['code_bytes'] for line in reversed(log) if line.startswith('{') and 'code_bytes' in line) \
        if any('code_bytes' in line for line in log) else None
    if size is None:                    # default's log holds the recorder's refusal to overwrite; the check run has the size
        assert name == 'default'
        return
    assert size == SIZES[name] < REGION


def test_the_default_image_is_unchanged_by_m86():
    digest = lambda n: hashlib.sha256((plan(n) / 'plan.bin').read_bytes()).hexdigest()
    assert digest('default') == digest('default-check')


def stock():
    from x100t_dev import stock_image
    return stock_image.load(next(k for k in stock_image.SOURCES if '100t' in k))


def test_every_m86_hook_replaces_a_stock_call_to_the_routine_it_wraps():
    from x100t_dev import still_effects as S
    image = stock()

    def target(site):
        word = image.u32(site)
        assert word >> 24 == 0xEB, hex(site)
        offset = word & 0xFFFFFF
        return site + 8 + 4 * (offset - ((offset >> 23) << 24))
    assert {target(site) for site in S.BKT_SITES} == {S.BKT_CLONE}
    for site, (routine, _) in S.ICON_SITES.items():
        assert target(site) == routine, hex(site)


@pytest.mark.parametrize('env,ok', [({'X100T_CUSTOM_BKT': '1', 'X100T_PHOTO_RECORD': '0'}, False), ({'X100T_CUSTOM_BKT': '1'}, True), ({}, True)])
def test_the_bracket_refuses_to_build_without_the_photo_record(env, ok):
    base = {k: v for k, v in os.environ.items() if not k.startswith('X100T_') or k == 'X100T_WRITE_GUARD'}
    r = subprocess.run([sys.executable, '-c', 'import x100t_dev.still_effects'], cwd=DEV, capture_output=True, text=True,
                       env=dict(base, PYTHONPATH=os.pathsep.join([str(DEV / 'src'), base.get('PYTHONPATH', '')]), **env))
    assert (r.returncode == 0) == ok, r.stderr[-400:]
    if not ok:
        assert 'needs the photo record' in r.stderr


# M87 correction (2026-12-23, X100T_M87_CUSTOM_SETTINGS_BKT.md): the custom bracket has its own menu page and is on by default. M86's default is
# X100T_CUSTOM_BKT=0 (byte-identical to M86's with every M87 switch at 0); without the photo record the bracket is left out, as before.
@pytest.mark.parametrize('env,want', [({}, (True, True, True, True)), ({'X100T_CUSTOM_BKT': '0'}, (True, True, True, False)),
                                      ({'X100T_FRAMING': '0'}, (False, True, True, True)),
                                      ({'X100T_PLAYBACK_ICONS': '0'}, (True, False, True, True)), ({'X100T_PLAYBACK': '0'}, (True, False, True, True)),
                                      ({'X100T_PHOTO_RECORD': '0'}, (True, True, False, False)), ({'X100T_CUSTOM_BKT': '1'}, (True, True, True, True))])
def test_the_proposed_default_and_each_fallback(env, want):
    base = {k: v for k, v in os.environ.items() if not k.startswith('X100T_') or k == 'X100T_WRITE_GUARD'}
    code = 'from x100t_dev import still_effects as S; print(S.FRAMING, S.PLAYBACK_ICONS, S.PHOTO_RECORD, S.CUSTOM_BKT)'
    r = subprocess.run([sys.executable, '-c', code], cwd=DEV, capture_output=True, text=True,
                       env=dict(base, PYTHONPATH=os.pathsep.join([str(DEV / 'src'), base.get('PYTHONPATH', '')]), **env))
    assert r.stdout.split() == [str(v) for v in want], r.stderr[-400:]


def test_no_switch_builds_the_proposed_default():
    digest = lambda n: hashlib.sha256((plan(n) / 'plan.bin').read_bytes()).hexdigest()
    assert digest('unset') == digest('m86')


def test_bracket_fields_are_the_measured_ones():
    text = (DEV / 'mod/x100t_custom_bracket_fields.h').read_text()
    # M87 correction (2026-12-23): the table names the recipe keys; mod/x100t_shooting.c's `looks` maps each key to its stock setting
    settings = dict(re.findall(r'\{(FX_STOCK_\w+), (0x\w+)\}', (DEV / 'mod/x100t_shooting.c').read_text()))
    fields = {int(settings[a], 16): int(b, 16) for a, b in re.findall(r'\{(FX_STOCK_\w+), (0x\w+)\}', text)}
    assert fields == {0x1a4: 0x508, 0x1a5: 0x504, 0x1a6: 0x600, 0x1a7: 0x604, 0x16e: 0x528}
