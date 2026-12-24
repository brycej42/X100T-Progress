# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 host tier: settings format 3 (X100T_M57_SETTINGS_V2.md, X100T_M57_SETTINGS_MIGRATION.md). The real load and save
state machine of mod/x100t_fx_settings.c, compiled for the host with sanitizers and driven against an in-memory card
(tests/host/settings_host.c): migration from formats 1 and 2, damaged, truncated, missing and future files, failed and
interrupted writes. Also the setting ID table the C code and the entry assembly share, against fx_menu. No emulator
run, no camera."""
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu, recipe_editor  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from m87_sources import without  # noqa: E402

BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/settings-host'
# M58 correction: NEGATIVE (value 17, two choices) makes eighteen values; COUNT is the values this build knows and
# writes. v3's default count stays 17: an M57-written file.
# M64 correction: MONOCHROMATIC COLOR (values 18-19, nineteen choices each) makes twenty.
LIMITS = (3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3)  # M72 correction (2026-12-08): + half-step HIGHLIGHT / SHADOW TONE
# M79 correction (2026-12-15, X100T_M79_NATIVE_VIGNETTE.md): + VIGNETTE (value 22, OFF / WEAK / MEDIUM / STRONG), now a
# settings value like the other effects rather than M78's separately loaded byte.
# M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): + SMOOTH SKIN EFFECT (value 23, OFF / WEAK / STRONG), in
# format 3's existing value slots: no new record.
COUNT = len(LIMITS)
KEYS = ('op', 'status', 'format', 'read_only', 'source', 'generation', 'target', 'loads', 'saves')
MISSING, DAMAGED, RANGE, VERIFY_FAILED, FUTURE, READ_ONLY = -7, -1, -2, -3, -4, -5


@pytest.fixture(scope='module')
def harness():
    WORK.mkdir(parents=True, exist_ok=True)
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    (WORK / 'settings_core.c').write_text(source[:source.index('/* M46: OK on one of our pages')])
    exe = WORK / 'settings_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', '-Wno-unused-function',
                           f'-I{DEV / "mod"}', f'-I{WORK}', str(DEV / 'tests/host/settings_host.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def drive(exe, card, *ops):
    done = subprocess.run([str(exe), str(card), *map(str, ops)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-2000:]
    out = []
    for line in done.stdout.split('\n'):
        if line:
            words = line.split()
            row = dict(zip(KEYS, [words[0]] + [int(w) for w in words[1:9]]))
            row['values'] = [int(w) for w in words[9:]]
            out.append(row)
    return out


# ---------------- records, built here from the documented layouts ----------------
def v1(values, generation=None):
    words = [0x31535846, 1, *values]
    total = 0x9e3779b9
    for w in words:
        total = ((total ^ w) * 16777619) & 0xffffffff
    return struct.pack('<11I', *words, total)


def v2(sets, generation, sixteen=None):
    """Format 2: sets maps a set index to (values, recipe name)."""
    body = struct.pack('<8I', 0x32535846, 2, generation, 512, 8, 36, 0, 0)
    for i in range(8):
        values, name = sets.get(i, ((), b''))
        row = list(values) + [0] * (16 - len(values))
        if sixteen and i in sixteen:
            row[sixteen[i][0]] = sixteen[i][1]
        body += struct.pack('<I16B16s', 1 if i in sets else 0, *row, name)
    body += bytes(188)
    return body + struct.pack('<I', zlib.crc32(body))


def v3(sets, generation, version=3, count=17):
    body = struct.pack('<8I', 0x54535846, version, generation, 512, 8, 52, count, 0)
    for i in range(8):
        values, name = sets.get(i, ((), b''))
        body += struct.pack('<I32B16s', 1 if i in sets else 0, *(list(values) + [0] * (32 - len(values))), name)
    body += bytes(60)
    return body + struct.pack('<I', zlib.crc32(body))


M56_VALUES = (2, 1, 4, 2, 1, 1, 2, 7, 2, 2, 1, 1, 3)     # every M56 value set, none at its default
SLOTS = {i: (tuple((v + i) % LIMITS[k] for k, v in enumerate(M56_VALUES)), b'SLOT%d' % (i + 1)) for i in range(7)}


def card(tmp_path, **files):
    d = tmp_path / 'card'
    d.mkdir(parents=True)
    for name, data in files.items():
        (d / name.replace('_', '.')).write_bytes(data)
    return d


def sets_of(data):
    """(present, values[32], name) per set of a format 3 record."""
    return [struct.unpack_from('<I32B16s', data, 32 + 52 * i) for i in range(8)]


def valid3(data):
    return len(data) == 512 and data[:4] == b'FXST' and struct.unpack_from('<I', data, 508)[0] == zlib.crc32(data[:508])


# ---------------- empty and new cards ----------------
def test_empty_card_loads_defaults_and_first_save_writes_fxsets_bin(harness, tmp_path):
    d = card(tmp_path)
    load, save = drive(harness, d, 'load', 'set', 13, 1, 'set', 15, 3, 'save')
    assert (load['status'], load['format'], load['source']) == (MISSING, 0, 2) and load['values'] == [0] * COUNT
    assert save['status'] == 0 and save['generation'] == 1
    data = (d / 'FXSETS.BIN').read_bytes()
    assert valid3(data) and struct.unpack_from('<8I', data) == (0x54535846, 3, 1, 512, 8, 52, COUNT, 0)
    assert sets_of(data)[7][1:18] == (0,) * 13 + (1, 0, 3, 0)
    assert not (d / 'FXSETS.ALT').exists() and not (d / 'EFFECTS.BIN').exists()
    again, = drive(harness, d, 'load')
    assert (again['status'], again['format'], again['generation']) == (0, 3, 1) and again['values'][13:] == [1, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0]     # M82 correction (2026-12-16): + SMOOTH SKIN at OFF; M79 correction (2026-12-15): + VIGNETTE at OFF; M58 correction: NEGATIVE (value 17) at its default; M64: MONOCHROMATIC COLOR too; M72 (2026-12-08): half-step tone too


def test_saves_alternate_and_count_generations(harness, tmp_path):
    d = card(tmp_path)
    rows = drive(harness, d, 'load', 'set', 0, 1, 'save', 'set', 0, 2, 'save', 'set', 0, 1, 'save')
    assert [r['generation'] for r in rows[1:]] == [1, 2, 3] and [r['target'] for r in rows[1:]] == [1, 0, 1]
    assert struct.unpack_from('<I', (d / 'FXSETS.BIN').read_bytes(), 8)[0] == 3
    assert struct.unpack_from('<I', (d / 'FXSETS.ALT').read_bytes(), 8)[0] == 2
    load, = drive(harness, d, 'load')
    assert (load['source'], load['generation'], load['values'][0]) == (0, 3, 1)


# ---------------- migration ----------------
def test_format_2_migrates_every_value_slot_and_name(harness, tmp_path):
    old = v2({**SLOTS, 7: (M56_VALUES, b'')}, 41)
    older = v2({7: ((1,) * 13, b'')}, 40)
    d = card(tmp_path, EFFECTS_BIN=older, EFFECTS_ALT=old)
    load, save = drive(harness, d, 'load', 'set', 14, 2, 'save')
    assert (load['status'], load['format'], load['source'], load['generation']) == (0, 2, 1, 41)
    assert load['values'] == list(M56_VALUES) + [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]       # M82 correction (2026-12-16): + SMOOTH SKIN; M79 correction (2026-12-15): + VIGNETTE; DATE STAMP and (M58 correction) NEGATIVE and (M64) MONOCHROMATIC COLOR and (M72, 2026-12-08) half-step tone take their defaults
    assert load['target'] == 0 and save['status'] == 0 and save['generation'] == 42
    data = (d / 'FXSETS.BIN').read_bytes()
    assert valid3(data)
    for i in range(7):
        present, *values, name = sets_of(data)[i]
        assert present == 1 and tuple(values[:13]) == SLOTS[i][0] and values[13:] == [0] * 19 and name.rstrip(b'\0') == SLOTS[i][1]
    assert sets_of(data)[7][1:18] == M56_VALUES + (0, 2, 0, 0)
    # The earlier files are never written again: an M56 build still reads them as they were.
    assert (d / 'EFFECTS.BIN').read_bytes() == older and (d / 'EFFECTS.ALT').read_bytes() == old
    load, = drive(harness, d, 'load')
    assert (load['format'], load['generation'], load['values'][14]) == (3, 42, 2)


def test_format_2_value_past_film_borders_refuses_that_record(harness, tmp_path):
    bad = v2({7: (M56_VALUES, b'')}, 9, sixteen={7: (13, 1)})
    good = v2({7: ((1,) * 13, b'')}, 8)
    load, = drive(harness, card(tmp_path, EFFECTS_BIN=bad, EFFECTS_ALT=good), 'load')
    assert (load['status'], load['source'], load['generation']) == (0, 1, 8) and load['values'][:13] == [1] * 13


def test_format_1_migrates_as_the_current_set(harness, tmp_path):
    d = card(tmp_path, EFFECTS_BIN=v1((2, 1, 3, 2, 1, 1, 0, 0)))     # format 1 values were at most 3 (M44)
    load, save = drive(harness, d, 'load', 'save')
    assert (load['status'], load['format'], load['generation']) == (0, 1, 0)
    assert load['values'] == [2, 1, 3, 2, 1, 1] + [0] * 18     # M82 correction (2026-12-16): twenty-four; M79 correction (2026-12-15): twenty-three; M58 correction: eighteen values; M64: twenty; M72 (2026-12-08): twenty-two
    bad, = drive(harness, card(tmp_path / 'b', EFFECTS_BIN=v1((0, 0, 4, 0, 0, 0, 0, 0))), 'load')
    assert (bad['status'], bad['format']) == (RANGE, 0)
    assert save['status'] == 0 and valid3((d / 'FXSETS.BIN').read_bytes())


def test_fxsets_present_means_earlier_files_are_not_read(harness, tmp_path):
    d = card(tmp_path, FXSETS_BIN=b'\0' * 100, EFFECTS_BIN=v2({7: (M56_VALUES, b'')}, 5))
    load, = drive(harness, d, 'load')
    assert (load['status'], load['format'], load['source']) == (DAMAGED, 0, 2) and load['values'] == [0] * COUNT


# ---------------- damaged and future files ----------------
@pytest.mark.parametrize('damage,expect', [
    (lambda b: b[:300], DAMAGED),                               # truncated
    (lambda b: b'', DAMAGED),                                   # empty
    (lambda b: b'XXXX' + b[4:], DAMAGED),                       # magic
    (lambda b: b[:100] + bytes([b[100] ^ 1]) + b[101:], DAMAGED),   # CRC
    (lambda b: b[:24] + struct.pack('<I', 33) + b[28:508] + struct.pack('<I', zlib.crc32(b[:24] + struct.pack('<I', 33) + b[28:508])), DAMAGED),
    (lambda b: b[:24] + struct.pack('<I', 0) + b[28:508] + struct.pack('<I', zlib.crc32(b[:24] + struct.pack('<I', 0) + b[28:508])), DAMAGED),
])
def test_damaged_file_falls_back_to_the_other(harness, tmp_path, damage, expect):
    good = v3({7: ((1,) * COUNT, b'')}, 6)
    newer = v3({7: ((2, 1) + (0,) * 15, b'')}, 7)
    load, = drive(harness, card(tmp_path, FXSETS_BIN=damage(newer), FXSETS_ALT=good), 'load')
    assert (load['status'], load['source'], load['generation']) == (0, 1, 6) and load['values'] == [1] * COUNT
    only, = drive(harness, _single(tmp_path, damage(newer)), 'load')
    assert (only['status'], only['source']) == (expect, 2) and only['values'] == [0] * COUNT


def test_longer_file_is_read_as_its_first_record(harness, tmp_path):
    """The loader asks for 512 bytes: a longer file's first 512 are one whole, checked record."""
    load, = drive(harness, _single(tmp_path, v3({7: ((2, 1) + (0,) * 15, b'')}, 7) + b'\0' * 16), 'load')
    assert (load['status'], load['generation'], load['values'][:2]) == (0, 7, [2, 1])


def _single(tmp_path, data):
    d = tmp_path / 'single'
    d.mkdir(parents=True)
    (d / 'FXSETS.BIN').write_bytes(data)
    return d


@pytest.mark.parametrize('index', range(COUNT))
def test_value_out_of_range_refuses_the_record(harness, tmp_path, index):
    values = [0] * COUNT
    values[index] = LIMITS[index]
    load, = drive(harness, card(tmp_path, FXSETS_BIN=v3({7: (values, b'')}, 3)), 'load')
    assert (load['status'], load['source']) == (RANGE, 2)


def test_values_a_later_build_added_survive_a_save(harness, tmp_path):
    # M79 correction (2026-12-15): value 22 is VIGNETTE now, so the value this build does not know moves to 23 (count 24);
    # the same property (an unknown later value survives a save) is asserted.
    # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): value 23 is SMOOTH SKIN now (set to WEAK here), so the
    # unknown value moves to 24 (count 25); the same property is asserted.
    values = [1] * 17 + [0, 0, 9, 0, 0, 2, 1, 200]        # value 24: unknown here, kept as it is
    d = card(tmp_path, FXSETS_BIN=v3({0: (values, b'C1'), 7: (values, b'')}, 4, count=25))
    load, save = drive(harness, d, 'load', 'set', 0, 2, 'save')
    assert load['status'] == 0 and save['status'] == 0
    data = (d / 'FXSETS.ALT').read_bytes()
    assert struct.unpack_from('<I', data, 24)[0] == 25
    assert list(sets_of(data)[7][1:26]) == [2] + [1] * 16 + [0, 0, 9, 0, 0, 2, 1, 200]
    assert list(sets_of(data)[0][1:26]) == values


def test_future_version_is_refused_and_never_overwritten(harness, tmp_path):
    future = v3({7: ((1,) * COUNT, b'')}, 50, version=4)
    current = v3({7: ((2, 1) + (0,) * 15, b'')}, 49)
    d = card(tmp_path, FXSETS_BIN=future, FXSETS_ALT=current)
    load, save = drive(harness, d, 'load', 'set', 0, 0, 'save')
    assert (load['status'], load['format'], load['read_only'], load['source']) == (0, 3, 1, 1)
    assert save['status'] == READ_ONLY
    assert (d / 'FXSETS.BIN').read_bytes() == future and (d / 'FXSETS.ALT').read_bytes() == current
    alone = _single(tmp_path, future)
    load, save = drive(harness, alone, 'load', 'save')
    assert (load['status'], load['format'], load['read_only']) == (FUTURE, 0, 1) and save['status'] == READ_ONLY
    assert (alone / 'FXSETS.BIN').read_bytes() == future and not (alone / 'FXSETS.ALT').exists()


# ---------------- failed and interrupted writes ----------------
def two_generations(tmp_path):
    return card(tmp_path, FXSETS_BIN=v3({7: ((1,) * COUNT, b'')}, 10), FXSETS_ALT=v3({7: ((2, 1, 2) + (0,) * 14, b'')}, 9))


def test_short_write_fails_and_keeps_the_previous_settings(harness, tmp_path):
    d = two_generations(tmp_path)
    load, save = drive(harness, d, 'load', 'set', 0, 0, 'fail-write', 200, 'save')
    assert load['target'] == 1 and save['status'] == VERIFY_FAILED and save['generation'] == 10
    load, = drive(harness, d, 'load')
    assert (load['generation'], load['values']) == (10, [1] * COUNT)


def test_failed_read_back_fails_the_save(harness, tmp_path):
    d = two_generations(tmp_path)
    _, save = drive(harness, d, 'load', 'set', 0, 0, 'fail-verify', 'save')
    assert save['status'] == VERIFY_FAILED


def test_failed_open_fails_the_save_and_writes_nothing(harness, tmp_path):
    d = two_generations(tmp_path)
    before = {p.name: p.read_bytes() for p in d.iterdir()}
    _, save = drive(harness, d, 'load', 'fail-open', 'FXSETS.ALT', 'save')
    assert save['status'] == MISSING and {p.name: p.read_bytes() for p in d.iterdir()} == before


@pytest.mark.parametrize('kept', [0, 4, 100, 508, 511])
def test_power_cut_during_a_save_leaves_the_previous_settings(harness, tmp_path, kept):
    d = two_generations(tmp_path)
    rows = drive(harness, d, 'load', 'set', 16, 1, 'cut', kept, 'save')
    assert rows[-1]['op'] == 'cut'
    load, = drive(harness, d, 'load')
    assert (load['status'], load['source'], load['generation'], load['values']) == (0, 0, 10, [1] * COUNT)
    _, save = drive(harness, d, 'load', 'set', 16, 1, 'save')      # the next save replaces the damaged file
    assert save['status'] == 0 and save['generation'] == 11


def test_migrated_card_power_cut_keeps_the_earlier_record(harness, tmp_path):
    old = v2({**SLOTS, 7: (M56_VALUES, b'')}, 41)
    d = card(tmp_path, EFFECTS_BIN=old)
    drive(harness, d, 'load', 'cut', 300, 'save')
    load, = drive(harness, d, 'load')       # FXSETS.BIN exists but is damaged: format 3 rules, no fallback
    assert (load['status'], load['format']) == (DAMAGED, 0) and (d / 'EFFECTS.BIN').read_bytes() == old


# ---------------- one setting table ----------------
def test_setting_ids_agree_between_c_assembly_and_menu():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    table = source[source.index('x100t_fx_setting_slots[FX_SETTING_SPAN] = {'):]
    table = table[table.index('{') + 1:table.index('};')]
    # M65 correction: the table has a development-only X100T_DIAGNOSTIC_CAPACITY branch; the default build is the #else branch.
    import re as _re
    # M87 correction (2026-12-23): the M87 options (default or not) take 0x414-0x426 of the spare slots, each under its own switch;
    # with the switches off the table is M86's (tests/m87_sources.py, tests/test_m87_shooting.py checks the switched one).
    table = without(table)
    table = _re.sub(r'#ifdef X100T_DIAGNOSTIC_CAPACITY.*?#else\n(.*?)#endif\n', r'\1', table, flags=_re.S)
    entries = [e.strip() for line in table.split('\n') for e in line.split('/*')[0].split(',') if e.strip()]
    assert len(entries) == 128      # M64 correction: 48 IDs; M65 correction: the span is 128 IDs (0x3e0-0x45f)
    # M66 correction: SETTING CONTROL's page (0x401) and its policies 0x402-0x409 (values 24-31) follow 0x400.
    # M67 correction (2026-12-07): UNSELECT RECIPE (0x40a) and COMPARE WITH CURRENT (0x40b) are action rows (A) after the
    # policies (X100T_M67_ACTIVE_RECIPE.md).
    # M76 correction (2026-12-11, X100T_M76_RECIPE_NAMING.md): RENAME RECIPE's text-entry rows NAME, CHARACTER, DELETE,
    # SET (0x40c-0x40f) are action rows, its page 0x410 a page setting and its RECIPE row 0x411 an action row.
    # M79 correction (2026-12-15): 0x412 is VIGNETTE (value 22), the first of the spare slots.
    # M82 correction (2026-12-16): 0x413 is SMOOTH SKIN EFFECT (value 23), the next spare slot.
    assert entries[32:] == ['A', 'P'] + [str(v) for v in range(24, 32)] + ['A', 'A'] + ['A'] * 4 + ['P', 'A'] + ['FX_VIGNETTE', 'FX_SMOOTH_SKIN'] + ['S'] * 76
    assert fx_menu.setting_of(fx_menu.VIGNETTE_VALUE) == 0x412 and fx_menu.setting_of(fx_menu.SKIN_VALUE) == 0x413
    names = ['FX_GRAIN_ROUGHNESS', 'FX_GRAIN_SIZE', 'FX_HALATION_STRENGTH', 'FX_HALATION_COLOR', 'FX_CHROME_EFFECT', 'FX_CHROME_BLUE',
             'FX_HALATION_SIZE', 'FX_CLARITY', 'FX_LEAKS', 'FX_LEAKS_COLOR', 'FX_LEAKS_EXPIRED', 'FX_BORDERS', 'FX_BORDERS_STYLE',
             'FX_STAMP', 'FX_STAMP_STYLE', 'FX_STAMP_FORMAT', 'FX_STAMP_CORNER', 'FX_NEGATIVE', 'FX_MONO_WC', 'FX_MONO_MG']
    value_of = {e: (int(e) if e.isdigit() else names.index(e)) for e in entries if e.isdigit() or e in names}
    for k, setting in enumerate(fx_menu.SETTING_IDS):
        assert value_of[entries[setting - 0x3e0]] == k, hex(setting)
    # M66 correction: + 0x401 (SETTING CONTROL's page); every policy setting agrees with setting_of.
    # M76 correction: + 0x410 (RENAME RECIPE's page).
    assert {0x3e0 + i for i, e in enumerate(entries) if e == 'P'} == set(range(0x3f0, 0x3f8)) | {0x401, 0x410} == set(fx_menu.PAGE_SETTINGS)
    assert all(value_of[entries[fx_menu.setting_of(v) - 0x3e0]] == v for v in range(24, 32))
    assert [e for e in entries[8:12]] == ['A'] * 4 and entries[29:32] == ['FX_NEGATIVE', 'FX_MONO_WC', 'FX_MONO_MG']     # M58 correction: 0x3fd is NEGATIVE; M64: 0x3fe-0x3ff MONOCHROMATIC COLOR
    assert 'x100t_fx_setting_slots' in (DEV / 'mod/x100t_still_entry.S').read_text()
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    assert '#define FX_LIMITS {%s}' % ', '.join(map(str, LIMITS)) in header


def test_menu_choices_and_recipe_keys_match_the_limits():
    # M58 correction: NEGATIVE is a value row of CREATIVE EFFECTS itself, between the FILM BORDERS and DATE STAMP pages.
    rows = [row for item in fx_menu.CREATIVE[2] for row in (item[1] if isinstance(item[1], tuple) else (item,))]
    labels = {o: values for o, _, values in rows}
    for index in (11, 12, 13, 14, 15, 16, 17):
        assert len(labels[index]) == LIMITS[index]
    assert recipe_editor.EFFECTS['date_stamp'] == ('off', 'on')
    assert len(recipe_editor.EFFECTS['date_stamp_style']) == LIMITS[14]
    assert len(recipe_editor.EFFECTS['date_stamp_format']) == LIMITS[15]
    assert len(recipe_editor.EFFECTS['date_stamp_corner']) == LIMITS[16]
