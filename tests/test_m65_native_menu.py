# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 host tier: the scalable native setting, page and icon layout (X100T_M65_NATIVE_MENU_ARCHITECTURE.md,
X100T_M65_SETTING_NAMESPACE.md) and MONOCHROMATIC COLOR availability by stock's row state
(X100T_M65_MONOCHROMATIC_AVAILABILITY.md). The default build and the development-only capacity build
(X100T_FX_DEFINES=X100T_DIAGNOSTIC_CAPACITY) are both read; only the default build is ever installed by default. No
emulator run, no camera; the emulator evidence is reports/m65_tools/runs.py (avail, diag, diag-b)."""
import importlib
import json
import re
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu, memory_layout as ml, shooting_menu, still_effects as se  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from m87_sources import without  # noqa: E402

SOURCE = (DEV / 'mod/x100t_fx_settings.c').read_text()
HEADER = (DEV / 'mod/x100t_fx_settings.h').read_text()
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text().replace('\r\n', '\n')
EFFECTS = (DEV / 'mod/x100t_still_effects.c').read_text()
BRANCHES = re.compile(r'#ifdef X100T_DIAGNOSTIC_CAPACITY\n(.*?)#else\n(.*?)#endif\n', re.S)
COMMENT = re.compile(r'/\*.*?\*/', re.S)


def slot_table(diagnostic):
    table = SOURCE[SOURCE.index('x100t_fx_setting_slots['):].replace('\r\n', '\n')
    table = without(table[table.index('{') + 1:table.index('};')])       # M87 correction (2026-12-23): the M87 options' entries are switched (tests/m87_sources.py)
    table = BRANCHES.sub(lambda m: m.group(1) if diagnostic else m.group(2), table)
    table = COMMENT.sub('', table)
    return [e.strip() for e in table.replace('\n', ' ').split(',') if e.strip()]


def test_span_is_128_ids():
    assert '#define FX_SETTING_SPAN 128u' in HEADER and '#define FX_PAGE_SLOTS 16' in HEADER
    assert 'cmp r12, #128' in ENTRY
    assert fx_menu.PAGE_SLOTS == 16


def test_default_build_has_no_diagnostic_entries():
    default = slot_table(False)
    # M66 correction: the default build adds SETTING CONTROL: its page 0x401 (P) and policies 0x402-0x409 (values 24-31).
    # M67 correction (2026-12-07): UNSELECT RECIPE (0x40a) and COMPARE WITH CURRENT (0x40b) are action rows (A) after the
    # policies (X100T_M67_ACTIVE_RECIPE.md).
    assert len(default) == 128 and default[32:42] == ['A', 'P'] + [str(v) for v in range(24, 32)]
    # M76 correction (2026-12-11): RENAME RECIPE (X100T_M76_RECIPE_NAMING.md): its rows 0x40c-0x40f (A), page 0x410 (P) and RECIPE row 0x411 (A).
    assert default[42:44] == ['A', 'A'] and default[44:48] == ['A'] * 4 and default[48:50] == ['P', 'A'] and default[50:] == ['FX_VIGNETTE', 'FX_SMOOTH_SKIN'] + ['S'] * 76  # M82 correction (2026-12-16): 0x413 is SMOOTH SKIN EFFECT (value 23), the next spare slot (X100T_M82_SMOOTH_SKIN.md); M79 correction (2026-12-15): 0x412 is VIGNETTE (value 22), the first spare slot (X100T_M79_NATIVE_VIGNETTE.md)
    assert default[0x3fd - 0x3e0:0x400 - 0x3e0] == ['FX_NEGATIVE', 'FX_MONO_WC', 'FX_MONO_MG']
    assert not fx_menu.DIAGNOSTIC_CAPACITY
    # M66 correction: a ninth page, SETTING CONTROL, on the first spare group (0x2c) with page setting 0x401.
    # M76 correction (2026-12-11): a tenth, RENAME RECIPE, on the next spare group (0x15) with page setting 0x410.
    # M87 correction (2026-12-23): the M87 options' pages follow, on the spare groups shooting_menu.GROUPS names.
    assert fx_menu.PAGE_GROUPS == (0x2e, 0x2f, 0x29, 0x28, 0x1a, 0x19, 0x18, 0x1d, 0x2c, 0x15) + shooting_menu.GROUPS
    assert fx_menu.PAGE_SETTINGS == tuple(range(0x3f0, 0x3f8)) + (0x401, 0x410)
    assert 'DIAGNOSTIC' not in json.dumps(fx_menu.NESTED_ICONS) and 'DIAGNOSTIC' not in repr(fx_menu.CREATIVE)


def test_capacity_build_table():
    diagnostic = slot_table(True)
    assert len(diagnostic) == 128
    assert diagnostic[0x3fd - 0x3e0:0x400 - 0x3e0] == ['S', 'S', 'S']           # 0x3fd-0x3ff become stock's
    assert diagnostic[0x410 - 0x3e0:0x415 - 0x3e0] == ['P'] * 5
    assert diagnostic[0x43f - 0x3e0] == 'FX_NEGATIVE'
    assert diagnostic[0x45e - 0x3e0:] == ['FX_MONO_WC', 'FX_MONO_MG']
    assert diagnostic[32] == 'A'


def test_capacity_build_menu(monkeypatch):
    """fx_menu read again with the capacity define, then restored to the default build for the other tests."""
    monkeypatch.setenv('X100T_FX_DEFINES', 'X100T_DIAGNOSTIC_CAPACITY')
    try:
        diag = importlib.reload(fx_menu)
        groups, settings, ids = diag.PAGE_GROUPS, diag.PAGE_SETTINGS, tuple(diag.SETTING_IDS[17:20])
        items, icons = repr(diag.CREATIVE), dict(diag.NESTED_ICONS)
    finally:
        monkeypatch.delenv('X100T_FX_DEFINES')
        importlib.reload(fx_menu)
    assert not fx_menu.DIAGNOSTIC_CAPACITY and len(fx_menu.PAGE_GROUPS) == 10 + len(shooting_menu.GROUPS)     # M66 correction: + SETTING CONTROL; M76 correction (2026-12-11): RENAME RECIPE (X100T_M76_RECIPE_NAMING.md): + group 0x15
    assert groups == (0x2e, 0x2f, 0x29, 0x28, 0x1a, 0x19, 0x18, 0x1d, 0x2c, 0x15, 0x0d, 0x0a, 0x1c) + shooting_menu.GROUPS
    assert settings == tuple(range(0x3f0, 0x3f8)) + tuple(range(0x410, 0x415))
    assert ids == (0x43f, 0x45e, 0x45f)
    for level in range(1, 6):
        assert f"'DIAGNOSTIC {level}'" in items and icons[f'DIAGNOSTIC {level}'] == 'mono-color'
    assert items.index("'DIAGNOSTIC 5'") < items.index("'NEGATIVE'")        # NEGATIVE inside the last page


def test_spare_groups_are_free_in_stock(x100t):
    for group in fx_menu.SPARE_PAGE_GROUPS + fx_menu.PAGE_GROUPS:
        assert struct.unpack('<I', x100t.read(fx_menu.GROUP_ROOTS + 4 * group, 4))[0] == 0, hex(group)
    assert all(g >= 0xa for g in fx_menu.SPARE_PAGE_GROUPS)     # the title switch starts at group 0xa


def test_layout_blocks():
    blocks = {name.split(' ')[0]: (offset, size) for offset, size, name, *_ in ml.STATE_BLOCKS}
    assert blocks['x100t_fx_pages'] == (0x1500, 0x80) and se.PAGES_AT == 0x1500
    assert blocks['x100t_fx_row_icons'] == (0x1580, 0x200) and (se.ICONS_AT, se.ICONS_BYTES) == (0x1580, 0x200)
    assert blocks['x100t_fx_mono_rows'] == (0x1780, 0x20) and se.MONO_ROWS_AT == 0x1780
    ml.check_state_blocks()
    assert '#define ROW_ICONS 64' in SOURCE and 'i < ROW_ICONS && x100t_fx_row_icons[i * 2]' in SOURCE


def test_toned_film_predicate_shared():
    assert re.search(r'static inline int fx_mono_toned_film\(unsigned int film\)\s*\{\s*'
                     r'return \(film >= 7u && film <= 10u\) \|\| \(film >= 20u && film <= 23u\);\s*\}', HEADER)
    assert 'static int toned_film' not in EFFECTS and 'fx_mono_toned_film(film)' in EFFECTS


def test_row_state_entry_and_install(x100t):
    assert struct.unpack('<I', x100t.read(se.ROW_STATE, 4))[0] == se.ROW_STATE_WORD == 0xe92d49f0
    entry = ENTRY.split('x100t_row_state_entry:')[1].split('.global')[0]
    assert 'bl x100t_fx_row_disabled' in entry and '.word STOCK_ROW_STATE_WORD' in entry and 'b STOCK_ROW_STATE_BACK' in entry
    assert '#2' in entry                                                        # stock's disabled state
    body = SOURCE[SOURCE.index('int x100t_fx_row_disabled('):SOURCE.index('/* M65 RAW CONVERSION added films')]
    assert 'fx_mono_toned_film(film)' in body and 'LIVE_FILM' in body and '++x100t_fx_mono_rows[7]' in body
    assert '#define LIVE_FILM (*(volatile unsigned int *)0xca278cu)' in SOURCE
    install = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert "u32(board, ROW_STATE) != ROW_STATE_WORD" in install


def test_mono_rows_table():
    assert fx_menu.ANY_KEY == 0xffffffff
    source = (DEV / 'src/x100t_dev/fx_menu.py').read_text()
    assert ("TABLE['mono_rows'] = pack([page_settings[label], mono_key, page_settings['MONOCHROMATIC COLOR'], ANY_KEY, 0, 0, 0, 0])"
            in source)
