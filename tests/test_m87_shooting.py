# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 host tier: CUSTOM SETTINGS BKT, FILM ROLL and the slot reading they share (mod/x100t_shooting.c, x100t_custom_bracket.c,
x100t_film_roll.c), compiled whole for the host with sanitizers (tests/host/shooting_host.c). HOST ONLY: emulator evidence
is tests/test_m87_evidence.py's."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'src'))
WORK = DEV / 'reports/m87-prov/host-shooting'
BIN = next(DEV.glob('llvm-mingw-*/bin'))
STOCK = dict(PROFILE_READ='stock_read', PROFILE_WRITE='stock_write', PROFILE_CURRENT='stock_current', APPLY_SETTING='stock_apply_setting', APPLY_CURRENT_SETTINGS='stock_apply',
             MAP_SETTING_CODE='stock_map', SELECTED_INDEX='stock_selected', CURRENT_CAPTURE='stock_capture', CLONE='stock_clone')
START, FINISH, CANCEL = 0, 1, 2
BKT, F1, F2, F3, _, LENGTH, RECIPE, LOCK, REVIEW, COUNTER, STATE, USED, KEPT = range(13)


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    out = ''
    for name in ('x100t_shooting.c', 'x100t_custom_bracket.c', 'x100t_film_roll.c'):
        text = (DEV / 'mod' / name).read_text()
        for macro in STOCK:                     # the stock addresses, which the three files repeat, become the models
            text = re.sub(rf'#define {macro} 0x[0-9a-f]+u\n', '', text)
        out += text + '\n'
    defines = ''.join(f'#define {k} ((unsigned int){v})\n' for k, v in STOCK.items())
    out = 'volatile unsigned int x100t_fx_options[FX_OPTION_COUNT];\n' + defines + re.sub(r'(?m)^#define (FILM_SETTING|STAGE_NUMBER|STAGE_DRIVE|DRIVE_FILM_BRACKET) .*$', '', out)
    out = '#define FILM_SETTING 0x193\n#define STAGE_NUMBER 0x16bcu\n#define STAGE_DRIVE 0x4a8u\n#define DRIVE_FILM_BRACKET 5u\n' + out
    # length() and limits in one translation unit: the files' static names do not collide except these
    (WORK / 'shooting_core.c').write_text(out)
    exe = WORK / 'shooting_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=undefined',
                           '-fsanitize-trap=undefined', '-Wall', '-Wno-unused-function', '-Wno-unused-parameter', '-Wno-int-to-pointer-cast',
                           '-DX100T_CUSTOM_BKT', '-DX100T_FILM_ROLL', '-DX100T_REVIEW_SETTING=6', '-DX100T_REVIEW_OFF=5',
                           f'-I{DEV / "mod"}', f'-I{WORK}',
                           str(DEV / 'tests/host/shooting_host.c'), '-static', '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    return exe


def drive(exe, *ops):
    done = subprocess.run([str(exe)], input='\n'.join(ops) + '\n', capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout.splitlines()


def state(line):
    parts = [p.strip() for p in line.split('|')]
    live = parts[2].split()
    return dict(opts=[int(v) for v in parts[0].split()[1:]], left=int(parts[1].split()[1]), locked=int(parts[1].split()[3]),
                live=[int(v) for v in live[1:7]], review=int(live[8]), drive=int(live[10]), fx=[int(v) for v in parts[3].split()[1:]],
                bkt=[int(v) for v in parts[4].split()[1:]], saves=int(parts[5].split()[1]), label=parts[6] if len(parts) > 6 else '')


def frames(lines):
    return [tuple(int(v) for v in re.findall(r'-?\d+', line)) for line in lines if line.startswith('frame')]


SLOTS = [f'slot {s} {s} {s % 5} {(s + 1) % 5} {(s + 2) % 5} {(s + 3) % 5} {(s + 4) % 5}' for s in range(7)]


def expected(n, s):
    return (n, s, s, s % 5, (s + 1) % 5, (s + 2) % 5, (s + 3) % 5, (s + 4) % 5)


# -- CUSTOM SETTINGS BKT ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize('chosen', [(0, 1, 2), (6, 5, 4), (3, 3, 3), (2, 1, 0), (0, 6, 0), (4, 2, 6), (1, 3, 5)])
def test_each_frame_takes_its_slot(host, chosen):
    ops = [*SLOTS, *(f'opt {F1 + n} {(s - n) % 7}' for n, s in enumerate(chosen)), 'opt 0 1', 'bracket']
    rows = frames(drive(host, *ops))
    assert [r[:8] for r in rows] == [expected(n + 1, s) for n, s in enumerate(chosen)]


def test_every_ordered_triple_of_slots_is_reachable_and_stored_as_its_own_choice(host):
    seen = set()
    for a in range(7):
        ops = [*SLOTS, 'opt 0 1']
        for b in range(7):
            for c in range(7):
                ops += [f'opt {F1} {a}', f'opt {F2} {(b - 1) % 7}', f'opt {F3} {(c - 2) % 7}', 'bracket']
        rows = frames(drive(host, *ops))
        seen |= {tuple(r[1] for r in rows[i:i + 3]) for i in range(0, len(rows), 3)}
    assert len(seen) == 343


def test_a_favorite_wins_as_its_recall_does_and_a_partial_one_keeps_the_slots_other_values(host):
    rows = frames(drive(host, *SLOTS, 'fx 0 20 3', 'fav 1 11 4 20 2 21 1', 'fav 2 -1 -1', 'opt 0 1', 'bracket'))
    assert rows[0][2] == 0 and rows[0][8:] == (1, 3, 0)                 # C1: its own film and half step
    assert rows[1][2:4] == (11, 4) and rows[1][4:8] == expected(2, 1)[4:8] and rows[1][8:] == (1, 2, 1)
    assert rows[2][:8] == expected(3, 2) and rows[2][8:] == (1, 0, 0)     # a favorite without film or settings: the slot's


def test_the_bracket_puts_drive_on_film_simulation_bkt_and_off_returns_to_single(host):
    out = [state(x) for x in drive(host, 'opt 0 1', 'tick', 'opt 0 0', 'tick')]
    assert [(s['drive'], s['bkt'][0], s['opts'][BKT]) for s in out] == [(5, 0, 1), (5, 0, 1), (0, 1, 0), (0, 1, 0)]


@pytest.mark.parametrize('value', [0, 1, 5, 6, 7, 9])
def test_any_stock_drive_write_gives_the_bracket_back(host, value):
    out = [state(x) for x in drive(host, 'opt 0 1', f'store 0x248 {value}', 'tick')]
    assert out[-1]['bkt'][0] == 1 and out[-1]['opts'][BKT] == 0 and out[-1]['drive'] == value


def test_stock_film_simulation_bkt_is_untouched_while_off(host):
    rows = frames(drive(host, *SLOTS, 'store 0x248 5', 'store 0x193 3', 'tick', 'bracket'))
    assert {r[1] for r in rows} == {-1} and {r[2] for r in rows} == {3} and {r[8] for r in rows} == {0}


def test_the_bracket_and_its_frames_survive_a_power_cycle(host):
    out = [state(x) for x in drive(host, 'opt 1 4', 'opt 2 4', 'opt 3 4', 'opt 0 1', 'boot', 'tick')]
    assert out[-1]['bkt'] == [0, 5, 6, 7] and out[-1]['opts'][:4] == [1, 4, 4, 4]


def test_a_damaged_option_byte_is_its_default(host):
    out = [state(x) for x in drive(host, 'opt 0 1', 'boot 1')]
    assert out[-1]['opts'][:10] == [0] * 10


# -- FILM ROLL ----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize('key, total', [(0, 36), (1, 24), (2, 12)])
def test_a_roll_counts_down_ends_and_restores_review(host, key, total):
    out = [state(x) for x in drive(host, f'opt {LENGTH} {key}', f'roll {START}', *['photo 0 0 0'] * total, 'tick', 'photo 0 0 0')]
    assert out[1]['left'] == total and out[1]['review'] == 5 and out[1]['label'] == f'ROLL {total} LEFT'
    assert [s['left'] for s in out[2:2 + total]] == list(range(total - 1, -1, -1))
    assert out[-2]['label'] == 'ROLL COMPLETE' and out[-2]['review'] == 2 and out[-2]['left'] == -1
    assert out[-1]['opts'][USED] == total                                 # a photo after the end counts nothing


@pytest.mark.parametrize('stage, used', [
    ('0 0 0', 1),                                                       # single; RAW+JPEG is the same one development
    ('1 5 0;2 5 0;3 5 0', 1), ('1 8 0;2 8 0;3 8 0', 1), ('1 9 0;2 9 0;3 9 0', 1),  # FILM SIMULATION, ISO, WHITE BALANCE BKT
    ('1 6 0;2 6 0;3 6 0', 3), ('1 7 0;2 7 0;3 7 0', 3),              # AE BKT, DYNAMIC RANGE BKT: each frame acquired
    ('0 0 9', 0),                                                       # RAW CONVERSION
    ('1 1 0;2 1 0;3 1 0;4 1 0;5 1 0', 5)])                              # CONTINUOUS
def test_accounting(host, stage, used):
    out = [state(x) for x in drive(host, f'roll {START}', *(f'photo {s}' for s in stage.split(';')))]
    assert out[-1]['opts'][USED] == used


def test_the_lock_refuses_every_recipe_change_and_nothing_else(host):
    changes = ['store 0x193 7', 'store 0x1a4 4', 'store 0x1a5 4', 'store 0x1a6 4', 'store 0x1a7 4', 'store 0x16e 4', 'live 2 3']
    before, *after = [state(x) for x in drive(host, f'roll {START}', *changes, 'store 0x248 1')]
    assert before['locked'] and after[-1]['live'] == before['live'] and after[-1]['fx'] == before['fx'] and after[-1]['drive'] == 1
    free = [state(x) for x in drive(host, f'opt {LOCK} 1', f'roll {START}', *changes)]
    assert free[-1]['live'] == [7, 4, 4, 4, 4, 4] and free[-1]['fx'][2] == 3


def test_a_rolls_length_recipe_and_lock_are_fixed_while_it_is_loaded(host):
    out = [state(x) for x in drive(host, f'roll {START}', f'opt {LENGTH} 2', f'opt {RECIPE} 3', f'opt {LOCK} 1')]
    assert out[-1]['opts'][LENGTH:LOCK + 1] == [0, 0, 0]


@pytest.mark.parametrize('end, state_word', [(FINISH, 3), (CANCEL, 4)])
def test_finish_keeps_the_recipe_and_cancel_restores_what_it_replaced(host, end, state_word):
    before = ['store 0x193 9', 'store 0x1a4 3', 'store 0x1a5 2', 'store 0x1a6 1', 'store 0x1a7 0', 'store 0x16e 4',
              *(f'live {i} 1' for i in range(24))]
    out = [state(x) for x in drive(host, *SLOTS, 'fx 4 2 4', *before, f'opt {RECIPE} 5', f'roll {START}', 'photo 0 0 0', f'roll {end}', 'boot')]
    was, rolling, ended = out[-6], out[-4], out[-2]
    assert rolling['live'] == [4, 4, 0, 1, 2, 3] and rolling['fx'][2] == 4 and sum(rolling['fx']) == 4
    assert ended['opts'][STATE] == state_word and ended['review'] == 2
    if end == CANCEL:
        assert ended['live'] == was['live'] and ended['fx'] == was['fx']
    else:
        assert ended['live'] == rolling['live'] and ended['fx'] == rolling['fx']


def test_every_live_effect_value_survives_the_packed_record(host):
    header = re.sub(r'/\*.*?\*/|\\\n', '', (DEV / 'mod/x100t_fx_settings.h').read_text(), flags=re.S)
    limits = [int(v.rstrip('u')) for v in re.search(r'#define FX_LIMITS \{(.*?)\}', header)[1].split(',')]
    assert max(limits) <= 32
    out = [state(x) for x in drive(host, *(f'live {i} {n - 1}' for i, n in enumerate(limits)), f'opt {RECIPE} 1', f'roll {START}', f'roll {CANCEL}')]
    assert out[-1]['fx'] == [n - 1 for n in limits] and sum(out[-2]['fx']) == 0


def test_a_refused_recipe_starts_no_roll(host):
    out = [state(x) for x in drive(host, f'opt {RECIPE} 2', 'refuse 1', f'roll {START}')]
    assert out[-1]['opts'][STATE] == 0 and out[-1]['review'] == 2


def test_an_interrupted_roll_resumes_at_its_count(host):
    out = [state(x) for x in drive(host, f'roll {START}', *['photo 0 0 0'] * 5, 'boot', 'photo 0 0 0')]
    assert out[-2]['left'] == 31 and out[-1]['left'] == 30 and out[-1]['locked']


def test_power_lost_between_the_last_frame_and_the_end_still_ends(host):
    out = [state(x) for x in drive(host, f'opt {LENGTH} 2', f'roll {START}', *['photo 0 0 0'] * 12, 'boot', 'tick')]
    assert out[-1]['opts'][STATE] == 2 and out[-1]['review'] == 2


def test_a_second_start_changes_nothing(host):
    out = [state(x) for x in drive(host, f'roll {START}', 'photo 0 0 0', f'roll {START}')]
    assert out[-1]['opts'][USED] == 1


def test_one_write_request_per_counted_exposure(host):
    out = [state(x) for x in drive(host, f'roll {START}', 'photo 0 0 0', 'photo 1 5 0', 'photo 2 5 0', 'photo 3 5 0')]
    assert [b['saves'] - a['saves'] for a, b in zip(out, out[1:])] == [1, 1, 0, 0]


# ---------------- the setting table with the M87 options switched on ----------------
def slot_entries(on):
    """x100t_fx_setting_slots with exactly the switches in `on` defined."""
    from m87_sources import SWITCHES, without
    text = (DEV / 'mod/x100t_fx_settings.c').read_text()
    table = text[text.index('x100t_fx_setting_slots[FX_SETTING_SPAN] = {'):]
    table = table[table.index('{') + 1:table.index('};')]
    for name in on:
        table = re.sub(rf'#ifdef {name}\n(.*?)#else\n.*?#endif\n', r'\1', table, flags=re.S)
    table = re.sub(r'#ifdef X100T_DIAGNOSTIC_CAPACITY.*?#else\n(.*?)#endif\n', r'\1', without(table, SWITCHES), flags=re.S)
    table = re.sub(r'/\*.*?\*/', '', table, flags=re.S)
    return [e.strip() for e in table.replace('\n', ' ').split(',') if e.strip()]


@pytest.mark.parametrize('on', [(), ('X100T_CUSTOM_BKT',), ('X100T_SLOT_NAMES',), ('X100T_CUSTOM_BKT', 'X100T_SLOT_NAMES'),
                                ('X100T_CUSTOM_BKT', 'X100T_FRAMING_STYLE', 'X100T_FILM_ROLL', 'X100T_SLOT_NAMES')])
def test_every_switch_combination_keeps_128_entries_and_each_options_own_ids(on):
    entries = slot_entries(on)
    want = {'X100T_CUSTOM_BKT': (0x414, ['P', '48', '49', '50', '51']), 'X100T_FRAMING_STYLE': (0x419, ['52']),
            'X100T_FILM_ROLL': (0x41a, ['P', '53', '54', '55', '56', '57', 'A']), 'X100T_SLOT_NAMES': (0x421, ['P'] + ['A'] * 5)}
    assert len(entries) == 128 and entries[0x427 - 0x3e0:] == ['S'] * (0x460 - 0x427)
    for name, (first, values) in want.items():
        at = first - 0x3e0
        assert entries[at:at + len(values)] == (values if name in on else ['S'] * len(values)), name


def test_only_switched_code_changed_in_the_recipe_file():
    """With every switch off, x100t_fx_recipes.c is M86's sealed text but for the macros and declarations listed here."""
    import difflib
    from m87_sources import sealed, without
    new = without((DEV / 'mod/x100t_fx_recipes.c').read_text())
    lines = [line for line in difflib.unified_diff(sealed('mod/x100t_fx_recipes.c').splitlines(), new.splitlines(), lineterm='', n=0)
             if line[0] in '+-' and line[:3] not in ('+++', '---') and line[1:].strip()]
    allowed = ('x100t_shooting.h', 'active_file', 'static void opened(int status, int value);', 'FAV_', 'name_part', 'unsigned int m', 'for (m = 0',
               'm -= 4', 'if (m >= 4', '        ;', 'fav_', 'custom_names', 'as save_text', 'favorite suffix', 'return m', '{', '}', 'slots[s]', 'recipes')
    assert lines and not [line for line in lines if not any(word in line for word in allowed)]
