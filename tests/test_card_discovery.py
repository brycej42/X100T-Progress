# SPDX-License-Identifier: GPL-2.0-or-later
"""Card film discovery and naming, compiled for the host with AddressSanitizer and UBSan. Host evidence only.

Rules follow Jake's film_file_id and film_loader.c: NNN*.JSN or NNN*.JSO, 7 to 12 characters, one slot per ID from
200, two files with one ID both out. Recipes name card films by the loaded file name.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

import pytest

DEV = Path(__file__).resolve().parents[1]
ROOT = DEV.parents[1]
MOD = DEV / 'mod'
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/parser-host'
FIELDS = ('status', 'seen', 'candidates', 'duplicates', 'ignored', 'beyond', 'claimed', 'duplicated')


def compile_host(cards):
    from x100t_dev import film_sources
    WORK.mkdir(parents=True, exist_ok=True)
    source = WORK / 'film-sources.gen.c'
    source.write_text(film_sources.source_text(film_sources.all_rows()))
    exe = WORK / f'discovery_host_{cards}.exe'
    jsmn = next((ROOT / '.tools/x100t-dev/adapted').rglob('jsmn.h'), None) or next((ROOT / 'decomp/mods').rglob('jsmn.h'))
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                           '-Wno-int-to-pointer-cast', '-Wno-pointer-to-int-cast', '-Wno-int-conversion', f'-DFILM_CARDS={cards}',
                           f'-I{MOD}', f'-I{jsmn.parent}', str(DEV / 'tests/host/parser_host.c'), str(source), '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


@pytest.fixture(scope='module')
def host4():
    return compile_host(4)


@pytest.fixture(scope='module')
def host16():
    return compile_host(16)


def call(exe, *argv):
    done = subprocess.run([str(exe), *argv], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    return done.stdout.split()


def listing(exe, *names):
    words = call(exe, 'list', *names)
    report = dict(zip(FIELDS, map(int, words[:8])))
    report['files'] = [None if word == '-' else word for word in words[8:]]
    return report


@pytest.mark.parametrize('name, slot', [('200.JSN', 0), ('201.JSN', 1), ('203FILM.JSN', 3), ('202abc.jso', 2), ('200CNCV3.JSO', 0), ('201film.JSN', 1)])
def test_jake_names_claim_their_id_slot(host4, name, slot):
    report = listing(host4, name)
    assert report['candidates'] == 1 and report['claimed'] == 1 << slot and report['files'][slot] == name


@pytest.mark.parametrize('name', ['20.JSN', 'ABC.JSN', '2X0.JSN', '200.JSON', '200.TXT', '200JSN', '200', '2000ABCDE.JSN', '199X.JSN', '216X.JSN', '999.JSN', '.JSN200'])
def test_other_names_are_ignored(host4, name):
    report = listing(host4, name)
    assert (report['ignored'], report['candidates'], report['claimed']) == (1, 0, 0)


@pytest.mark.parametrize('name', ['204.JSN', '212CNCV3.JSN', '215Z.JSO'])
def test_ids_beyond_this_capacity_are_counted_not_loaded(host4, host16, name):
    report = listing(host4, name)
    assert (report['beyond'], report['candidates'], report['claimed']) == (1, 0, 0)
    wide = listing(host16, name)
    slot = int(name[:3]) - 200
    assert wide['claimed'] == 1 << slot and wide['files'][slot] == name


def test_two_files_with_one_id_both_stay_out(host4):
    report = listing(host4, '201A.JSN', '201B.JSN', '200.JSN')
    assert report['duplicates'] == 2 and report['duplicated'] == 2 and report['files'] == ['200.JSN', None, None, None]


def test_three_files_with_one_id_count_three(host4):
    assert listing(host4, '202A.JSN', '202B.JSN', '202C.JSO')['duplicates'] == 3


def test_slots_follow_ids_not_order(host4):
    report = listing(host4, '203.JSN', '200.JSN')
    assert report['files'] == ['200.JSN', None, None, '203.JSN']


def test_every_jake_id_has_a_slot_at_sixteen(host16):
    names = [f'{200 + i}F.JSN' for i in range(16)]
    report = listing(host16, *reversed(names))
    assert report['claimed'] == 0xffff and report['files'] == names and report['beyond'] == 0


@pytest.mark.parametrize('seed', range(4))
def test_sixteen_slots_and_duplicates_do_not_depend_on_order(host16, seed):
    import random
    names = [f'{200 + i}F.JSN' for i in range(16)] + ['205B.JSO', '215ZZZ~1.JSN', '216X.JSN', '2XX.JSN']
    random.Random(seed).shuffle(names)
    report = listing(host16, *names)
    assert report['claimed'] == 0xffff and report['duplicated'] == 1 << 5 | 1 << 15
    assert report['candidates'] == 18 and report['ignored'] == 2 and report['duplicates'] == 4
    assert [report['files'][i] for i in (0, 14)] == ['200F.JSN', '214F.JSN']


@pytest.mark.parametrize('field, length, name', [
    ('C:\\FUJIMOD\\FILMS\\200.JSN', 7, '200.JSN'),
    ('200CNCV3JSN', 12, '200CNCV3.JSN'),
    ('200     JSN', 7, '200.JSN'),
    ('README     ', 6, 'README'),
    ('200 my long film name.JSN', 25, '200 my long'),
])
def test_stock_name_fields_become_names(host4, field, length, name):
    words = call(host4, 'entry', field)
    assert int(words[0]) == length and ' '.join(words[1:]) == name


def recipe_case(exe, film, *loaded):
    path = WORK / 'discovery-case.jsn'
    path.write_text(json.dumps({'v': 1, 'name': 'R', 'film_simulation': film}))
    return dict(zip(('assigned', 'loaded', 'refused', 'skipped', 'films', 'films_refused', 'partial'), map(int, call(exe, 'case', 'recipe', str(path), *loaded))))


@pytest.mark.parametrize('film, loaded, accepted', [
    ('200.JSN', ['200.JSN'], 1),
    ('201FILM.JSN', ['201FILM.JSN'], 1),
    ('201film.jsn', ['201FILM.JSN'], 1),
    ('201FILM.JSN', ['201OTHER.JSN'], 0),
    ('201A.JSN', ['201A.JSN', '201B.JSN'], 0),
    ('200.JSN', [], 0),
    ('204.JSN', ['204.JSN'], 0),
    ('Provia', ['200.JSN'], 1),
])
def test_recipes_name_loaded_card_films(host4, film, loaded, accepted):
    result = recipe_case(host4, film, *loaded)
    assert (result['loaded'], result['refused']) == (accepted, 1 - accepted)


def test_no_fixed_card_file_names_remain():
    for source in ('x100t_fx_recipes.c', 'x100t_fx_directory.c'):
        code = re.sub(r'/\*.*?\*/', '', (MOD / source).read_text(encoding='utf8'), flags=re.S)
        assert '"200.JSN"' not in code and '"203.JSN"' not in code, source


def test_tile_icon_bound_matches_the_table():
    entry = (MOD / 'x100t_still_entry.S').read_text(encoding='utf8')
    recipes = (MOD / 'x100t_fx_recipes.c').read_text(encoding='utf8')
    bound = int(re.search(r'cmp r0, #(\d+)\s+@ FX_TILE_ICONS', entry)[1])
    assert f'#define FX_TILE_ICONS {bound}' in recipes
