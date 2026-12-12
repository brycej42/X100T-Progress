# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: half-step HIGHLIGHT / SHADOW TONE (mod/x100t_tone.c, X100T_M72_HALF_STEP_TONE.md).

The mod's own C, compiled for the host with AddressSanitizer and UBSan (tests/host/tone_host.c), against the stock tone
grid read from the verified X100T 1.11 image, compared with an independent Python definition written from the
contract: a half value mixes its lower integer neighbor's grid entry with the next level's at stock's blend rule
(0x109bf18) with t = 64; both controls at half steps mix bilinearly (the HL mix at each SH level, then their SH mix).
All 81 HL x SH combinations of -2..+2 in half steps, every variant 0-3, and negative controls: other weights, invalid
half values, keys outside the tone-indexed ranges, keys not at the anchor level, and the RAW development suspension.
M72 corrections (2026-12-08): the second block (keys 100-199, the same layout) mixes too, as Velvia shoots from it; and
keys 200-224 (200 + HL index * 5 + SH index), which 7 lookups per shot use.
Host only: no ARM execution, no camera."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(DEV / 'reports'))
from x100t_dev import stock_image  # noqa: E402
from m71_tools.gain_grid import BASE, ORDER, blend, grid, key  # noqa: E402

BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/tone-host-m72'
IMG = stock_image.load('x100t-111')
N, ROWS = grid(IMG)
HL_SETTING, SH_SETTING = 0x1a6, 0x1a7
HALVES = {1: -1.5, 2: -0.5, 3: 0.5, 4: 1.5}           # FX_TONE_HL / FX_TONE_SH values
LEVELS = [x / 2 for x in range(-4, 5)]                # -2, -1.5, ..., +2


def build(name, *defines):
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / f'{name}.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', '-DX100T_TONE_HOST', *defines,
                           f'-I{DEV / "mod"}', str(DEV / 'tests/host/tone_host.c'), str(DEV / 'mod/x100t_tone.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


@pytest.fixture(scope='module')
def grid_file():
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / 'grid.bin'                           # regenerable build input, from the verified image
    path.write_bytes(IMG.read(BASE, 48 * N))
    return path


@pytest.fixture(scope='module')
def native(grid_file):
    return build('tone_host')


def run(exe, grid_file, lines):
    done = subprocess.run([str(exe), str(grid_file)], input='\n'.join(lines) + '\n', capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-3000:]
    return done.stdout.splitlines()


def lookups(exe, grid_file, cases):
    """cases: (hl value, sh value, suspended, key) -> ([22 fields], [8 report words])"""
    out = []
    for line in run(exe, grid_file, ['T %d %d %d %d' % c for c in cases]):
        fields, report = line.split('|')
        out.append(([int(v) for v in fields.split()], [int(v) for v in report.split()]))
    return out


def split(level):
    """A level -2..+2 in half steps -> (stock anchor level, mod half value)."""
    if level == int(level):
        return int(level), 0
    anchor = int(level - 0.5) if level > 0 else int(level - 0.5)
    return anchor, {v: k for k, v in HALVES.items()}[level]


def independent(hl, sh, variant, block=0):
    """The contract, written apart from the C: integer levels read the grid; a half level mixes its two neighbors."""
    def entry(h, s):
        return ROWS[block + key(h, s, variant)]
    def hl_mix(s):
        if hl == int(hl):
            return entry(int(hl), s)
        return blend(entry(int(hl - 0.5), s), entry(int(hl + 0.5), s), 64)
    if sh == int(sh):
        return hl_mix(int(sh))
    return blend(hl_mix(int(sh - 0.5)), hl_mix(int(sh + 0.5)), 64)


def test_split_maps_every_level_to_its_lower_neighbor():
    assert [split(v) for v in LEVELS] == [(-2, 0), (-2, 1), (-1, 0), (-1, 2), (0, 0), (0, 3), (1, 0), (1, 4), (2, 0)]


@pytest.mark.parametrize('block', [0, 100])      # M72 correction (2026-12-08): + block 100
def test_all_81_combinations_every_variant_match_the_independent_definition(native, grid_file, block):
    cases, expect = [], []
    for variant in range(4):
        for hl in LEVELS:
            for sh in LEVELS:
                (ha, hh), (sa, sh_half) = split(hl), split(sh)
                cases.append((hh, sh_half, 0, block + key(ha, sa, variant)))
                expect.append(independent(hl, sh, variant, block))
    got = lookups(native, grid_file, cases)
    assert len(got) == 324
    assert [g for g, _ in got] == expect
    mixed = sum(1 for (_, report), c in zip(got, cases) if report[1])
    assert mixed == 4 * (81 - 25)                     # every combination with a half step mixes; integers never do


def test_the_second_block_has_the_first_blocks_layout():
    """M72 correction (2026-12-08): over every variant and other-control level, HL levels in keys 100-199 move only
    fields that HL moves in keys 0-99 (7-20), SH levels only fields SH moves there (0-14), and both move some field.
    With Velvia's observed keys 161/181 at HL +1/+2 (batch 5) this is the evidence that the second block shares the
    HL x 20 + SH x 4 + variant layout."""
    def moved(block, control):
        out = set()
        for variant in range(4):
            for level in (-2, -1, 1, 2):
                for other in (-2, -1, 0, 1, 2):
                    a, b = ((0, other), (level, other)) if control == 'HL' else ((other, 0), (other, level))
                    x, y = ROWS[block + key(*a, variant)], ROWS[block + key(*b, variant)]
                    out |= {i for i in range(22) if x[i] != y[i]}
        return out
    for control in ('HL', 'SH'):
        assert moved(100, control) and moved(100, control) <= moved(0, control)
    assert moved(0, 'HL') <= set(range(1, 21)) - set(range(2, 7)) and moved(0, 'SH') <= set(range(0, 15))


def test_integer_values_are_exact_stock_entries(native, grid_file):
    cases = [(0, 0, 0, k) for k in range(100)]
    got = lookups(native, grid_file, cases)
    assert [g for g, _ in got] == [ROWS[k] for k in range(100)]
    assert all(r[1] == 0 and r[0] == 1 for _, r in got)


def test_half_steps_lie_between_their_neighbors(native, grid_file):
    for variant in range(4):
        for half, level in HALVES.items():
            for other in (-2, 0, 2):
                lo, hi = int(level - 0.5), int(level + 0.5)
                (g, _), = lookups(native, grid_file, [(half, 0, 0, key(lo, other, variant))])
                a, b = ROWS[key(lo, other, variant)], ROWS[key(hi, other, variant)]
                assert all(min(x, y) <= v <= max(x, y) for v, x, y in zip(g, a, b))
                (g, _), = lookups(native, grid_file, [(0, half, 0, key(other, lo, variant))])
                a, b = ROWS[key(other, lo, variant)], ROWS[key(other, hi, variant)]
                assert all(min(x, y) <= v <= max(x, y) for v, x, y in zip(g, a, b))


def test_bilinear_order_differs_from_the_other_order_by_at_most_one(native, grid_file):
    worst = 0
    for variant in range(4):
        for hl in HALVES.values():
            for sh in HALVES.values():
                e = lambda h, s: ROWS[key(h, s, variant)]  # noqa: E731
                h0, h1, s0, s1 = int(hl - 0.5), int(hl + 0.5), int(sh - 0.5), int(sh + 0.5)
                sh_first = blend(blend(e(h0, s0), e(h0, s1), 64), blend(e(h1, s0), e(h1, s1), 64), 64)
                worst = max(worst, max(abs(x - y) for x, y in zip(sh_first, independent(hl, sh, variant))))
    assert worst <= 1


@pytest.mark.parametrize('weight', [0, 63, 65, 128])
def test_a_wrong_weight_is_detected(grid_file, weight):
    """Negative control: the mod built with another blend weight no longer matches the definition."""
    exe = build(f'tone_host_w{weight}', f'-DHALF={weight}')
    cases = [(h, 0, 0, key(int(HALVES[h] - 0.5), 0, 1)) for h in HALVES]
    got = lookups(exe, grid_file, cases)
    assert [g for g, _ in got] != [independent(HALVES[h], 0, 1) for h in HALVES]


def test_invalid_half_values_change_nothing(native, grid_file):
    cases = [(h, s, 0, key(0, 0, 1)) for h, s in ((5, 0), (0, 5), (9, 9), (255, 0), (0, 255))]
    got = lookups(native, grid_file, cases)
    assert all(g == ROWS[key(0, 0, 1)] and r[1] == 0 for g, r in got)


def test_keys_200_to_224_copy_the_second_blocks_variant_0():
    """M72 correction (2026-12-08): the evidence for the third range's layout."""
    assert all(ROWS[200 + j] == ROWS[100 + 4 * j] for j in range(25))


def small(h, s_):
    return 200 + ORDER.index(h) * 5 + ORDER.index(s_)


def test_keys_200_to_224_all_81_combinations_match_the_independent_definition(native, grid_file):
    """M72 correction (2026-12-08): the third range mixes by the same contract, with its own key arithmetic."""
    def entry(h, s_):
        return ROWS[small(h, s_)]
    def expect(hl, sh):
        def hl_mix(s_):
            return entry(int(hl), s_) if hl == int(hl) else blend(entry(int(hl - 0.5), s_), entry(int(hl + 0.5), s_), 64)
        return hl_mix(int(sh)) if sh == int(sh) else blend(hl_mix(int(sh - 0.5)), hl_mix(int(sh + 0.5)), 64)
    cases, want = [], []
    for hl in LEVELS:
        for sh in LEVELS:
            (ha, hh), (sa, sh_half) = split(hl), split(sh)
            cases.append((hh, sh_half, 0, small(ha, sa)))
            want.append(expect(hl, sh))
    got = lookups(native, grid_file, cases)
    assert [g for g, _ in got] == want
    assert sum(1 for _, r in got if r[1]) == 81 - 25


def test_keys_outside_the_tone_ranges_are_refused_and_left_as_stock(native, grid_file):
    """M72 correction (2026-12-08): the refused range is now keys >= 225 (was >= 100); report word 7 keeps the key."""
    other = [k for k in sorted(ROWS) if k >= 225]
    cases = [(4, 4, 0, k) for k in other] + [(4, 0, 0, 0xFFFFFFFF)]
    got = lookups(native, grid_file, cases)
    assert [g for g, _ in got[:-1]] == [ROWS[k] for k in other]
    assert got[-1][0] == ROWS[min(ROWS, key=lambda k: list(ROWS).index(k))]   # stock's unknown-key fallback: entry 0
    assert all(r[5] == 1 and r[1] == 0 for _, r in got)
    assert [r[7] for _, r in got] == other + [0xFFFFFFFF]


def test_keys_not_at_the_anchor_level_are_left_as_stock(native, grid_file):
    """A stock value changed elsewhere (C1-C7, a recipe, a reset) is never overridden by a stored half step."""
    cases, expect = [], []
    for half, level in HALVES.items():
        anchor = int(level - 0.5)
        for stock in (-2, -1, 0, 1, 2):
            if stock == anchor:
                continue
            cases += [(half, 0, 0, key(stock, 0, 1)), (0, half, 0, key(0, stock, 1))]
            expect += [ROWS[key(stock, 0, 1)], ROWS[key(0, stock, 1)]]
    got = lookups(native, grid_file, cases)
    assert [g for g, _ in got] == expect and all(r[1] == 0 for _, r in got)


def test_suspension_leaves_every_lookup_as_stock(native, grid_file):
    cases = [(4, 1, 1, key(1, -2, v)) for v in range(4)]
    got = lookups(native, grid_file, cases)
    assert [g for g, _ in got] == [ROWS[key(1, -2, v)] for v in range(4)]
    assert all(r[6] == 1 and r[1] == 0 for _, r in got)


def test_menu_choice_and_display_agree(native, grid_file):
    """Picker keys 0-4 are +2..-2, 5-8 are -1.5, -0.5, +0.5, +1.5 (value rows: their anchors' keys 4, 3, 2, 1). Choosing
    a key records the half step (or clears it), and the translate hook shows the half key only while stock holds the
    anchor."""
    lines, expect = [], []
    for setting, index in ((HL_SETTING, 0), (SH_SETTING, 1)):
        for chosen in range(9):
            lines.append('C %d %d' % (setting, chosen))
            half = chosen - 4 if chosen >= 5 else 0
            state = [0, 0]
            state[index] = half
            expect.append('%d %d' % tuple(state))
            anchor_key = 5 - half if half else chosen        # the key stock stores
            for stock_key in range(5):
                lines.append('K %d %d' % (setting, stock_key))
                expect.append(str(chosen if half and stock_key == anchor_key else stock_key))
        lines.append('C %d 0' % setting)                    # leave the other control clear
        expect.append('0 0')
    assert run(native, grid_file, lines) == expect


def test_stock_keys_clear_a_half_step_and_other_settings_do_not(native, grid_file):
    lines = ['C %d 8' % HL_SETTING, 'C %d 2' % HL_SETTING, 'C %d 7' % SH_SETTING, 'C %d 9' % SH_SETTING,
             'C %d 3' % SH_SETTING]
    assert run(native, grid_file, lines) == ['4 0', '0 0', '0 3', '0 3', '0 0']


# ---------------- recipes (X100T_M72_TONE_RECIPE_COMPATIBILITY.md) ----------------
from test_parser_host import WORK as PARSER_WORK, host as parser  # noqa: E402,F401  (the sanitized parser harness)

RECIPE = dict(v=1, name='T', film_simulation='Velvia')


def tones(parser_exe, body, name='tone.jsn'):
    import json
    path = PARSER_WORK / name
    path.write_text(body if isinstance(body, str) else json.dumps(body))
    done = subprocess.run([str(parser_exe), 'tones', 'recipe', str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    return tuple(int(v) for v in done.stdout.split())


@pytest.mark.parametrize('key', ['highlight', 'shadow'])
@pytest.mark.parametrize('level', LEVELS)
def test_every_level_loads_as_anchor_and_half(parser, key, level):
    anchor, half = split(level)
    text = '{"v": 1, "name": "T", "film_simulation": "Velvia", "%s": %s}' % (key, ('%g' % level) if half else '%d' % level)
    valid, hl_input, sh_input, hl_half, sh_half = tones(parser, text)
    assert valid == 1
    got = (hl_input, hl_half) if key == 'highlight' else (sh_input, sh_half)
    assert got == (2 - anchor, half)
    assert (sh_half if key == 'highlight' else hl_half) == 0


@pytest.mark.parametrize('text', ['1', '1.0', '1.00', '-2', '0', '-0'])
def test_integer_recipes_are_unchanged(parser, text):
    valid, hl_input, _, hl_half, _ = tones(parser, '{"v": 1, "name": "T", "film_simulation": "Velvia", "highlight": %s}' % text)
    assert (valid, hl_input, hl_half) == (1, 2 - int(float(text)), 0)


@pytest.mark.parametrize('text', ['1.25', '0.75', '-0.4', '2.5', '-2.5', '1.55', '1.05', '1e0', '1.', '0.50001'])
def test_other_fractions_are_refused_never_rounded(parser, text):
    valid, *_ = tones(parser, '{"v": 1, "name": "T", "film_simulation": "Velvia", "shadow": %s}' % text)
    assert valid == 0


def test_both_half_steps_in_one_recipe(parser):
    assert tones(parser, '{"v": 1, "name": "T", "film_simulation": "Velvia", "highlight": -0.5, "shadow": 1.5}') == (1, 3, 1, 2, 4)


def test_serializer_writes_the_half_step_only_while_stock_holds_its_anchor():
    source = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    assert 'if (half < 1u || half > 4u || input != 5 - (int)half)\n        return put_int(at, 2 - input);' in source
    assert 'at = put_tone(at, input, x100t_fx_values[FX_TONE_HL]);' in source
    assert 'at = put_tone(at, input, x100t_fx_values[FX_TONE_SH]);' in source
    assert 'if (i == FX_MONO_MG || i == FX_TONE_HL || i == FX_TONE_SH)' in source     # no separate keys


def test_future_format_refusal_is_kept():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert 'if (bytes >= 8 && file->magic == MAGIC && file->version > VERSION)\n        return FUTURE_FORMAT;' in source
