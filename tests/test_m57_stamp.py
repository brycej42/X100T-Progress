# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 host tier: DATE STAMP (mod/x100t_date_stamp.c) with FILM BORDERS (mod/x100t_film_borders.c), compiled for the host
with sanitizers on a full 4896 x 3264 plane (tests/host/stamp_host.c): the calendar against Python's, every format, style
and corner, every border style, the nine output sizes, invalid clocks, and the bounds of every write
(X100T_M57_DATE_STAMP.md). No emulator run, no camera."""
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/stamp-host'
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]
EPOCH = datetime(2000, 1, 1)
DRAW = ('result', 'outside', 'inside', 'on_frame', 'rx0', 'ry0', 'rx1', 'ry1', 'ax0', 'ay0', 'ax1', 'ay1', 'date', 'time', 'text4',
        'cx0', 'cy0', 'cx1', 'cy1')


@pytest.fixture(scope='module')
def stamp_host():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'stamp_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', f'-I{DEV / "mod"}', str(DEV / 'tests/host/stamp_host.c'),
                           str(DEV / 'mod/x100t_date_stamp.c'), str(DEV / 'mod/x100t_film_borders.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def text(exe, fmt, seconds):
    done = subprocess.run([str(exe), 'text', str(fmt), str(seconds)], capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr[-1500:]
    numbers, _, shown = done.stdout.rstrip('\r\n').partition('|')
    n, *rest = map(int, numbers.split())
    return n, shown, tuple(rest)


def draw(exe, stamp=1, style=0, fmt=0, corner=0, seconds=846_234_000, borders=0, border_style=0, size=SIZES[0]):
    done = subprocess.run([str(exe), 'draw', *map(str, (stamp, style, fmt, corner, seconds, borders, border_style, *size))],
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-1500:]
    return dict(zip(DRAW, map(int, done.stdout.split())))


def expected(fmt, when):
    yy, mm, dd = '%02d' % (when.year % 100), '%02d' % when.month, '%02d' % when.day
    return ["'%s %s %s" % (yy, mm, dd), "%s %s '%s" % (dd, mm, yy), "%s %s '%s" % (mm, dd, yy), '%02d:%02d' % (when.hour, when.minute)][fmt]


MOMENTS = [datetime(2000, 1, 1), datetime(2000, 2, 29, 23, 59), datetime(2000, 3, 1), datetime(2001, 1, 1), datetime(2004, 2, 29, 12, 0),
           datetime(2023, 2, 28, 23, 59), datetime(2023, 3, 1, 0, 0), datetime(2024, 2, 29), datetime(2024, 12, 31, 23, 59),
           datetime(2026, 1, 4, 7, 5), datetime(2026, 10, 25, 9, 0), datetime(2026, 12, 31, 23, 59), datetime(2027, 1, 1),
           datetime(2096, 2, 29, 6, 6), datetime(2099, 12, 31, 23, 59, 59)]


# ---------------- the calendar and the text ----------------
@pytest.mark.parametrize('when', MOMENTS, ids=lambda d: d.isoformat())
def test_text_matches_the_calendar(stamp_host, when):
    seconds = int((when - EPOCH).total_seconds())
    for fmt in range(4):
        n, t, parts = text(stamp_host, fmt, seconds)
        assert t == expected(fmt, when) and n == len(t)
        assert parts == (when.year, when.month, when.day, when.hour, when.minute)


def test_every_day_of_the_century_matches_on_a_sample(stamp_host):
    """Every 97th day from 2000 to 2099 at 13:37 (crosses every month length and leap rule this range has)."""
    day = EPOCH
    while day.year < 2100:
        when = day.replace(hour=13, minute=37)
        assert text(stamp_host, 0, int((when - EPOCH).total_seconds()))[1] == expected(0, when)
        day += timedelta(days=97)


@pytest.mark.parametrize('seconds', [int((datetime(2100, 1, 1) - EPOCH).total_seconds()), 0xffffffff, 4_000_000_000])
def test_clock_outside_2000_2099_gives_no_text(stamp_host, seconds):
    assert text(stamp_host, 0, seconds)[:2] == (0, '')


def test_invalid_format_gives_no_text(stamp_host):
    assert text(stamp_host, 4, 846_234_000)[:2] == (0, '')


# ---------------- drawing ----------------
def test_off_writes_nothing(stamp_host):
    r = draw(stamp_host, stamp=0)
    assert (r['result'], r['outside'], r['inside']) == (0, 0, 0)


@pytest.mark.parametrize('seconds', [int((datetime(2100, 1, 1) - EPOCH).total_seconds()), 0xffffffff])
def test_invalid_clock_writes_nothing(stamp_host, seconds):
    r = draw(stamp_host, seconds=seconds)
    assert (r['result'], r['outside'], r['inside']) == (0, 0, 0)


@pytest.mark.parametrize('bad', [dict(style=3), dict(corner=2), dict(fmt=4), dict(stamp=2)])
def test_invalid_setting_writes_nothing(stamp_host, bad):
    r = draw(stamp_host, **bad)
    assert (r['result'], r['outside'], r['inside']) == (0, 0, 0)


@pytest.mark.parametrize('fmt', range(4))
@pytest.mark.parametrize('style', range(3))
@pytest.mark.parametrize('corner', range(2))
def test_stamp_stays_in_its_box_and_corner(stamp_host, fmt, style, corner):
    r = draw(stamp_host, style=style, fmt=fmt, corner=corner)
    assert r['result'] == 1 + fmt and r['outside'] == 0 and r['inside'] > 0
    assert r['ax0'] <= r['rx0'] <= r['cx0'] and r['cx1'] <= r['rx1'] <= r['ax1'] and r['ay0'] <= r['ry0'] <= r['cy0'] and r['cy1'] <= r['ry1'] <= r['ay1']
    basis = min(r['ax1'] - r['ax0'], r['ay1'] - r['ay0'])
    margin, h = basis * 5 // 100, basis * 4 // 100 & ~1
    glow = h // 7 if style == 0 else 0
    assert r['ay1'] - margin + glow == r['ry1']                          # digits end 5 % of the shorter side up; the glow reaches past
    assert r['ry1'] - r['ry0'] == h + 2 * glow                           # 4 % tall
    if corner == 0:
        assert abs(r['rx1'] - glow - (r['ax1'] - margin)) <= 2
    else:
        assert abs(r['rx0'] + glow - (r['ax0'] + margin)) <= 2
    assert r['rx0'] % 2 == 0 and r['rx1'] % 2 == 0


def test_report_carries_date_time_and_text(stamp_host):
    r = draw(stamp_host, fmt=0, seconds=int((datetime(2024, 2, 29, 21, 7) - EPOCH).total_seconds()))
    assert r['date'] == 2024 << 16 | 2 << 8 | 29 and r['time'] == 21 << 8 | 7
    assert r['text4'].to_bytes(4, 'little') == b"'24 "


@pytest.mark.parametrize('border_style', range(5))
@pytest.mark.parametrize('size', [SIZES[0], SIZES[1], SIZES[8]])
def test_stamp_with_every_border_stays_off_the_frame(stamp_host, border_style, size):
    framed = draw(stamp_host, borders=1, border_style=border_style, size=size)
    plain = draw(stamp_host, size=size)
    assert framed['result'] == 1 and framed['outside'] == 0 and framed['on_frame'] == 0 and framed['inside'] > 0
    # The frame shrinks the picture area on at least one side the stamp uses (the bottom), except 35-TO-120's sides.
    assert framed['ay1'] < plain['ay1']


@pytest.mark.parametrize('size', SIZES)
def test_every_size_is_stamped_inside_its_window(stamp_host, size):
    r = draw(stamp_host, size=size)
    assert r['result'] == 1 and r['outside'] == 0
    w, h = r['ax1'] - r['ax0'], r['ay1'] - r['ay0']
    assert abs(w * size[1] - h * size[0]) <= 2 * max(size)      # the saved window has the output's aspect


def test_deterministic(stamp_host):
    assert draw(stamp_host, fmt=3, style=0) == draw(stamp_host, fmt=3, style=0)


# ---------------- recorded emulator evidence (reports/m57-prov, reports/m57_tools/check.py) ----------------
import json  # noqa: E402

EVIDENCE = json.loads((DEV / 'reports/m57-prov/m57.json').read_text())


@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


def test_recorded_run_count_and_no_failure():
    assert EVIDENCE['failed'] == [] and EVIDENCE['runs'] >= 80 and len(EVIDENCE['checks']) == 83


def test_inventory_counts():
    inventory = json.loads((DEV / 'reports/m57-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert inventory['total'] == 65 and inventory['milestone'] == 'M57'
    assert inventory['counts'] == {'NOT IMPLEMENTED': 29, 'BLOCKED': 15, 'HOST ONLY': 3, 'EMULATOR PARTIAL': 7, 'EMULATOR VERIFIED': 11,
                                   'HARDWARE VERIFIED': 0, 'HARDWARE LIMITATION': 0}
    rows = {r['name']: r for r in inventory['features']}
    assert rows['DATE STAMP']['status'] == 'EMULATOR VERIFIED' and rows['DATE STAMP']['physical'] == 'not verified'
    assert set(rows['DATE STAMP']['records']) == {'implementation', 'completeness', 'algorithm_equivalence', 'accuracy', 'provenance', 'physical'}
    assert rows['FILM BORDERS']['status'] == 'EMULATOR VERIFIED' and rows['FILM BORDERS']['records']['completeness'].startswith('incomplete')


def test_memory_headroom_and_relocation():
    budget = json.loads((DEV / 'reports/m57-prov/budget.json').read_text())
    assert budget['m57']['headroom'] >= 16384 and budget['change']['relocated_to_mod_state'] == 36168
    assert budget['change']['image_change_without_relocation'] == budget['m57']['bytes'] + 36168 - budget['m56']['bytes']
    assert [p['name'] for p in budget['m57']['state_bss']] == ['.state_bss']
