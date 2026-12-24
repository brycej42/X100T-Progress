# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 SETTING CONTROL (X100T_M66_RECIPE_SETTING_CONTROL.md): the policy store on the real settings state machine
(host), the C sources that honor GLOBAL groups, and the menu page. Emulator evidence: reports/m66_tools/control_runs.py."""
import shutil
import struct
import subprocess
import zlib
from pathlib import Path

import pytest

from x100t_dev import custom_run, fx_menu

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/settings-host-m66'
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text().replace('\r\n', '\n')
HEADER = (DEV / 'mod/x100t_fx_settings.h').read_text().replace('\r\n', '\n')
PROFILES = (DEV / 'mod/x100t_fx_profiles.c').read_text().replace('\r\n', '\n')
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text().replace('\r\n', '\n')
GROUPS = {'GRAIN EFFECT': (0, 1), 'COLOR CHROME': (4, 5), 'HALATION': (2, 3, 6), 'CLARITY': (7,), 'LIGHT LEAKS': (8, 9, 10),
          'FILM BORDERS': (11, 12), 'NEGATIVE': (17,), 'DATE STAMP': (13, 14, 15, 16)}


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    core = SETTINGS[:SETTINGS.index('/* M46: OK on one of our pages')]
    policy = SETTINGS[SETTINGS.index('/* M66 SETTING CONTROL: each group'):SETTINGS.index('/* M48 FILM EFFECTS RESET')]
    (WORK / 'settings_core.c').write_text(core + policy)
    exe = WORK / 'settings_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', '-Wno-unused-function', '-DFX_HOST_POLICIES',
                           f'-I{DEV / "mod"}', f'-I{WORK}', str(DEV / 'tests/host/settings_host.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def drive(exe, card, *ops):
    done = subprocess.run([str(exe), str(card), *map(str, ops)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-2000:]
    return [line.split() for line in done.stdout.splitlines() if line]


def policy_lines(lines):
    return [tuple(int(w) for w in line[1:]) for line in lines if line[0] == 'policy']


def mask(*groups):
    return sum(1 << v for g in groups for v in GROUPS[g])


def test_policies_toggle_request_a_save_and_survive_a_power_cycle(host, tmp_path):
    lines = drive(host, tmp_path, 'load', 'policy', 0, 1, 'policy', 7, 1, 'policy', 3, 2, 'save', 'load', 'policy', 0, 1)
    p = policy_lines(lines)
    # mask, GLOBAL value mask, values 24-31, save pending
    assert p[0] == (1, mask('GRAIN EFFECT'), 1, 0, 0, 0, 0, 0, 0, 0, 1)
    assert p[1] == (0x81, mask('GRAIN EFFECT', 'DATE STAMP'), 1, 0, 0, 0, 0, 0, 0, 1, 1)
    assert p[2] == p[1]                                         # a value past GLOBAL is refused
    assert p[3][:10] == (0x81, mask('GRAIN EFFECT', 'DATE STAMP'), 1, 0, 0, 0, 0, 0, 0, 1)    # loaded from the card
    assert p[3][10] == 0                                        # unchanged: no save requested
    record = (tmp_path / 'FXSETS.BIN').read_bytes() if (tmp_path / 'FXSETS.BIN').exists() else (tmp_path / 'FXSETS.ALT').read_bytes()
    assert struct.unpack_from('<I', record, 448)[0] == 0x81 and struct.unpack_from('<I', record, 508)[0] == zlib.crc32(record[:508])


def test_back_to_from_custom_setting(host, tmp_path):
    p = policy_lines(drive(host, tmp_path, 'load', 'policy', 5, 1, 'policy', 5, 0))
    assert p[1][:2] == (0, 0) and p[1][2:10] == (0,) * 8


def test_earlier_record_reserved_word_is_the_policies(tmp_path):
    # an M57-M65 build wrote 0 in the word now named policies (reserved bytes): FROM CUSTOM SETTING everywhere
    # M75 correction (2026-12-10): the next reserved word is IMAGE SIZE's added ratio (was reserved[56], now aspect +
    # reserved[52]); an earlier record's 0 there means stock's own aspect (X100T_M75_CROP_ARCHITECTURE.md).
    assert 'unsigned int policies;' in HEADER and 'unsigned int aspect;' in HEADER and 'unsigned char reserved[12];' in HEADER
    assert HEADER.index('unsigned int policies;') < HEADER.index('unsigned int aspect;') < HEADER.index('unsigned char options[FX_OPTION_COUNT];') < HEADER.index('unsigned char roll[24];') < HEADER.index('unsigned char reserved[12];')
    # M87 correction (2026-12-23): reserved[52] is now options[16] + roll[24] + reserved[12]; an earlier record's 0 there is every option's default.
    assert '_Static_assert(sizeof(struct fx_settings_file) == 512' in HEADER


def test_group_values_match_the_menu_and_the_manual_order():
    c_groups = SETTINGS[SETTINGS.index('static const unsigned int policy_values'):SETTINGS.index('unsigned int fx_global_values')]
    assert c_groups.count('1u << FX_') == sum(len(v) for v in GROUPS.values())
    assert list(fx_menu.POLICY_GROUPS) == list(GROUPS)
    page = fx_menu.SETTING_CONTROL
    assert page[0] == 'SETTING CONTROL' and [row[1] for row in page[1]] == list(GROUPS)
    assert [row[0] for row in page[1]] == list(range(24, 32))
    assert [fx_menu.setting_of(v) for v in range(24, 32)] == list(range(0x402, 0x40a))
    assert page[1][0][2] == ((0, 'FROM CUSTOM SETTING', 'CUSTOM'), (1, 'GLOBAL'))
    # M79 correction (2026-12-15): VIGNETTE's value row follows the SETTING CONTROL page as CREATIVE EFFECTS' last row.
    # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): SMOOTH SKIN EFFECT's value row follows VIGNETTE's and is the
    # last row now; like VIGNETTE it is per set, in no SETTING CONTROL group.
    assert fx_menu.CREATIVE[2][-3] == page and fx_menu.NESTED_ICONS['SETTING CONTROL'] == 'recipes'
    assert fx_menu.CREATIVE[2][-2] == fx_menu.VIGNETTE_ROW and fx_menu.CREATIVE[2][-1] == fx_menu.SKIN_ROW


def test_recall_apply_save_and_update_honor_global_groups():
    recall = PROFILES[PROFILES.index('static void recall(int from)'):]
    recall = recall[:recall.index('\n}\n')]
    assert recall.count('publish_owned(') == 5 and ' publish(' not in recall      # recipe, its slot or Off; a slot or Off
    assert 'store_owned(set, live);' in PROFILES and 'store_owned(set, before_edit);' in PROFILES
    apply = RECIPES[RECIPES.index('global = fx_global_values();'):]
    assert apply.index('if (!(global >> i & 1u))') < apply.index('fx_settings_changed(i, recipe->values[i]);')
    assert 'serialize_titled(update_name, own ? own->values : 0, global)' in RECIPES
    assert 'return serialize_titled(title, 0, 0u);' in RECIPES             # SAVE AS NEW writes the live values


def test_entries_route_policies_to_the_changed_hook():
    header = HEADER[HEADER.index('static inline int fx_setting_index'):]
    assert 'slot < FX_EFFECT_COUNT || slot - FX_POLICY_FIRST < FX_POLICY_COUNT' in header[:400]
    table = SETTINGS[SETTINGS.index('x100t_fx_setting_slots[FX_SETTING_SPAN] = {'):]
    # M67 correction (2026-12-07): UNSELECT RECIPE (0x40a) and COMPARE WITH CURRENT (0x40b) are action rows after the
    # policies (X100T_M67_ACTIVE_RECIPE.md); the policies' entries are unchanged.
    # M76 correction (2026-12-11): RENAME RECIPE's text-entry rows 0x40c-0x40f are action rows (X100T_M76_RECIPE_NAMING.md);
    # the policies' entries are unchanged.
    assert 'A, P, 24, 25, 26, 27, 28, 29, 30, 31, A, A, A, A, A, A,' in table[:table.index('};')]


def test_reset_leaves_the_policies():
    reset = SETTINGS[SETTINGS.index('            for (i = 0; i < FX_SETTING_COUNT; ++i)\n                fx_settings_changed(i, 0);'):]
    assert reset.index('FX_SETTING_COUNT') < 60       # FILM EFFECTS RESET loops over the effects only (0-19)


def test_driver_rows():
    assert custom_run.CREATIVE_ROW_NO_LIBRARY == 38 and custom_run.CREATIVE_ROW == 42
