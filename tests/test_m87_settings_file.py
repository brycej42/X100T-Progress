# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 favorite protection and CUSTOM SETTING NAMES on the card (X100T_M87_FAVORITE_PROTECTION.md, X100T_M87_CUSTOM_PROFILE_NAMES.md):
the writer and loader of SETTINGS.JSN in mod/x100t_fx_recipes.c, compiled whole for the host over real files
(tests/host/settings_file_host.c), with power cut at every byte. HOST ONLY: menus and card writes in the emulator are
tests/test_m87_evidence.py's."""
import json
import re
import subprocess
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
BIN = next(DEV.glob('llvm-mingw-*/bin'))
WORK = DEV / 'reports/m87-prov/host-settings'
INCLUDES = [DEV / p for p in ('mod', 'adapted/taylor/color-chrome/include', 'adapted/taylor/grain/include', 'adapted/taylor/grain',
                              'adapted/x100t/halation/include', 'adapted/jake/record-memory/include', 'adapted/upstream-m78/tone-effects/include',
                              'adapted/upstream-m81/smooth-skin/include', 'adapted/x100t/shim')] + [DEV.parents[1] / 'decomp/mods/lib/settings/generated']
OLD = {'version': 1, 'recipes': {'c1': 'STREET.JSN', 'c3': 'K2.JSN'}, 'films': {'hidden': [12]}, 'custom_names': {'c3': 'KODACHROME II'},
       'other': {'kept': 'as it is'}}


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    text = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    text, count = re.subn(r'(?m)^(#define [A-Z_]+) 0x[0-9a-f]{6}u\b', r'\1 ((unsigned int)stock_zero)', text)
    assert count > 10
    (WORK / 'recipes_core.c').write_text(text)
    exe = WORK / 'settings_file_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fno-builtin', '-w', '-DFILM_CARDS=16',
                           '-fsanitize=bounds,alignment,shift,integer-divide-by-zero', '-fsanitize-trap=all',
                           '-DX100T_PHOTO_RECORD', '-DX100T_CUSTOM_BKT', '-DX100T_FILM_ROLL', '-DX100T_SLOT_NAMES', '-DX100T_FAVORITE_GUARD',
                           '-DX100T_REVIEW_SETTING=6', '-DX100T_REVIEW_OFF=0', f'-I{WORK}', *(f'-I{p}' for p in INCLUDES),
                           str(DEV / 'tests/host/settings_file_host.c'), '-static', '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    return exe


@pytest.fixture
def card(host, tmp_path):
    (tmp_path / 'FUJIMOD/RECIPES').mkdir(parents=True)

    class Card:
        settings, backup = tmp_path / 'FUJIMOD/SETTINGS.JSN', tmp_path / 'FUJIMOD/SETTINGS.BAK'

        def power(self, *commands, code=0):
            done = subprocess.run([str(host), tmp_path.as_posix(), *map(str, commands)], capture_output=True, text=True, timeout=60)
            assert done.returncode == code, (done.returncode, done.stdout, done.stderr)
            rows = [line.split(' ', 2) for line in done.stdout.splitlines()]
            return ([int(r[1]) for r in rows if r[0] == 'status'], {int(r[1]): r[2] for r in rows if r[0] == 'favorite'},
                    {int(r[1]): r[2] for r in rows if r[0] == 'name'})
    c = Card()
    c.settings.write_text(json.dumps(OLD, indent=1))
    return c


FAVORITES, NAMES = {0: 'STREET.JSN', 2: 'K2.JSN'}, {2: 'KODACHROME II'}


@pytest.mark.parametrize('slot', range(7))
def test_every_slot_is_replaced_alone_and_survives_a_power_cycle(card, slot):
    status, now, names = card.power('load', 'favorite', slot, 'NEW.JSN')
    assert status == [0, 0] and now == FAVORITES | {slot: 'NEW.JSN'} and names == NAMES
    assert card.power('load')[1:] == (now, NAMES)
    left = json.loads(card.settings.read_text())
    assert left['recipes'] == {f'c{s + 1}': f for s, f in sorted(now.items())}
    assert {k: v for k, v in left.items() if k != 'recipes'} == {k: v for k, v in OLD.items() if k != 'recipes'}
    assert json.loads(card.backup.read_text()) == OLD


def test_power_cut_at_any_byte_keeps_the_old_favorites_or_the_new(card):
    """Every cut of either file, at 1-byte steps near its ends and 7-byte steps between."""
    size = len(card.settings.read_bytes()) + 40
    old = card.settings.read_bytes()
    seen = set()
    for file in ('SETTINGS.BAK', 'SETTINGS.JSN'):
        for at in [*range(0, 12), *range(12, size, 7), size]:
            card.settings.write_bytes(old)
            card.backup.unlink(missing_ok=True)
            card.power('cut', file, at, 'load', 'favorite', 2, 'NEW.JSN', code=40)
            _, now, names = card.power('load')
            assert names == NAMES and now in (FAVORITES, FAVORITES | {2: 'NEW.JSN'}), (file, at)
            seen.add((file, now[2]))
            status, now, _ = card.power('load', 'favorite', 5, 'LATER.JSN')              # and the next favorite can be saved
            assert status == [0, 0] and now[5] == 'LATER.JSN' and now[0] == 'STREET.JSN'
            assert card.power('load')[1] == now
    assert seen == {('SETTINGS.BAK', 'K2.JSN'), ('SETTINGS.JSN', 'K2.JSN'), ('SETTINGS.JSN', 'NEW.JSN')}


@pytest.mark.parametrize('trouble', [('full', 'SETTINGS.BAK'), ('fail', 'SETTINGS.BAK'), ('full', 'SETTINGS.JSN'), ('fail', 'SETTINGS.JSN')])
def test_a_failed_write_keeps_the_favorite(card, trouble):
    status, now, names = card.power(*trouble, 'load', 'favorite', 2, 'NEW.JSN')
    assert status[1] < 0 and (now, names) == (FAVORITES, NAMES)
    assert card.power('load')[1:] == (FAVORITES, NAMES)


def test_a_slot_saved_over_loses_only_its_favorite(card):
    status, now, names = card.power('load', 'release', 2)
    assert status == [0, 0] and now == {0: 'STREET.JSN'} and names == NAMES
    status, now, _ = card.power('load', 'release', 4)               # no favorite: nothing is written
    assert now == {0: 'STREET.JSN'}


def test_names_are_set_replaced_and_removed_without_touching_favorites(card):
    status, now, names = card.power('load', 'name', 0, 'STREET', 'name', 2, 'PORTRAIT 400', 'name', 6, 'STREET')
    assert status == [0, 0, 0, 0] and now == FAVORITES and names == {0: 'STREET', 2: 'PORTRAIT 400', 6: 'STREET'}      # duplicates allowed
    assert card.power('load')[1:] == (now, names)
    status, now, names = card.power('load', 'name', 2, '')
    assert status == [0, 0] and names == {0: 'STREET', 6: 'STREET'} and card.power('load')[1:] == (FAVORITES, names)


@pytest.mark.parametrize('text', [' LEAD', 'TRAIL ', 'QUOTE"', 'BACK\\SLASH', 'TAB\tTAB', 'SIXTEEN LETTERS1', 'lower', 'ÉTÉ'])
def test_a_name_the_keyboard_cannot_make_is_refused(card, text):
    status, now, names = card.power('load', 'name', 1, text)
    assert status[1] < 0 and names == NAMES and json.loads(card.settings.read_text()) == OLD


def test_malformed_names_on_the_card_leave_their_slot_unnamed(card):
    bad = dict(OLD, custom_names={'c1': 5, 'c2': '', 'c3': ' X', 'c4': 'OK', 'c5': 'A' * 16, 'c8': 'NO', 'x': 'NO', 'c6': ['A'], 'c7': 'A' * 15})
    card.settings.write_text(json.dumps(bad))
    assert card.power('load')[1:] == (FAVORITES, {3: 'OK', 6: 'A' * 15})


def test_a_card_from_before_m87_and_an_empty_card(card):
    legacy = {k: v for k, v in OLD.items() if k != 'custom_names'}
    card.settings.write_text(json.dumps(legacy))
    assert card.power('load')[1:] == (FAVORITES, {})
    assert card.power('load', 'name', 3, 'TRAVEL')[1:] == (FAVORITES, {3: 'TRAVEL'})
    assert {k: v for k, v in json.loads(card.settings.read_text()).items() if k != 'custom_names'} == legacy
    card.settings.unlink()
    card.backup.unlink()
    assert card.power('load')[1:] == ({}, {})                       # no file: the backup is not consulted either
    assert card.power('load', 'favorite', 0, 'A.JSN')[1:] == ({0: 'A.JSN'}, {})


def test_a_deleted_settings_file_does_not_come_back_from_the_backup(card):
    card.backup.write_text(json.dumps(OLD))
    card.settings.unlink()
    assert card.power('load')[1:] == ({}, {})
