# SPDX-License-Identifier: GPL-2.0-or-later
"""M42 host tier: the native access violations and the shutdown crash (X100T_M42_NATIVE_EXCEPTIONS.md), the code-buffer
commit fix, the film compatibility evaluator, and recorded image-output comparisons (X100T_M42_IMAGE_PIPELINE.md).
Static and recorded-output checks plus the fix's decision rule; no emulator run, no camera."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import code_buffer_commit as C  # noqa: E402

PROV = DEV / 'reports/m42-prov'
RUNS = DEV / 'reports/custom-run'
UNICORN = DEV / 'fork/fujimod/crates/emulator-cpu-unicorn/vendor/unicorn/qemu/accel/tcg/translate-all.c'
FACTORY = DEV / 'fork/fujimod/crates/emulator/src/board/factory.rs'
MiB = 1 << 20
BASE, END = 0x10000000, 0x10000000 + 128 * MiB


def records(name):
    return [json.loads(line) for line in (RUNS / name).read_text().splitlines() if line.strip()]


# ---------------- the fix's decision rule ----------------
@pytest.mark.parametrize('address, expected', [
    (BASE, None),                                          # Unicorn's 4 MiB request fits
    (END - 4 * MiB, None),                                 # ends exactly at the reservation end: fits
    (END - 4 * MiB + 0x18, (END - 4 * MiB, 4 * MiB)),      # crosses by 0x18: commit from its page to the end
    (BASE + 0x7c07000, (BASE + 0x7c07000, 0x3f9000)),      # the recorded crash offset
])
def test_commit_only_when_unicorns_request_would_cross_the_end(address, expected):
    assert C.decide(C.WRITE, address, C.MEM_RESERVE, C.PAGE_EXECUTE_READWRITE, C.MEM_PRIVATE, BASE, END, True) == expected


@pytest.mark.parametrize('change', [dict(kind=0), dict(kind=8), dict(code_buffer=False), dict(state=0x1000),
                                    dict(protect=0x04), dict(region_type=0x40000), dict(address=END + 8)])
def test_every_other_fault_is_left_alone(change):
    args = dict(kind=C.WRITE, address=END - 0x1000, state=C.MEM_RESERVE, protect=C.PAGE_EXECUTE_READWRITE,
                region_type=C.MEM_PRIVATE, code_buffer=True) | change
    assert C.decide(args['kind'], args['address'], args['state'], args['protect'], args['region_type'], BASE, END,
                    args['code_buffer']) is None


def test_fix_is_installed_by_the_package():
    if sys.platform == 'win32':
        assert C._handler is not None
    assert '_code_buffer_commit.install(_emulator_identity.select()' in (DEV / 'src/x100t_dev/__init__.py').read_text()


def test_vendored_unicorn_requests_four_mib_past_the_end():
    source = UNICORN.read_text(encoding='utf-8', errors='replace')
    assert '#define COMMIT_COUNT (1024)' in source
    assert re.search(r'if \(base_end >= right\) \{\s*size = base_end - base;', source)
    assert 'pub const TRANSLATION_CACHE_BYTES: u32 = 128 << 20;' in FACTORY.read_text(encoding='utf-8')


# ---------------- recorded evidence ----------------
def test_regression_notices_are_all_at_three_construction_and_run_sites():
    history = json.loads((PROV / 'av_history.json').read_text())
    full = [h for h in history if h['result'] and int(h['result'].split()[0]) > 100]
    assert len(full) >= 20
    for h in full:
        assert h['count'] in (78, 79)
        assert set(h['innermost']) <= {'exr2.py:779 finish', 'exr2.py:853 run', 'harness_board.py:108 _assemble'}


def test_probe_faults_are_code_buffer_commits():
    probe = json.loads((PROV / 'av/probe-long.json').read_text())
    assert probe['identity']['sha256'] == 'bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8'
    assert probe['total'] == 8
    for fault in probe['faults']:
        assert fault['access'] == 'write' and fault['module'].endswith('_native.pyd')
        assert (fault['at_fault']['state'], fault['at_fault']['allocation_protect']) == ('reserve', '0x40')
        assert fault['after_handling']['state'] == 'commit'
    firsts = [f for f in probe['faults'] if f['address'] == f['at_fault']['allocation_base']]
    assert len(firsts) == 4 and all(f['code'] == 'mov byte ptr [rax], 0x55' for f in firsts)


def test_crash_is_the_commit_that_crosses_the_reservation_end():
    full = records('m42-crash-av2-full.av.jsonl')
    assert json.loads((RUNS / 'm42-crash-av2-full.exit').read_text())['exit_hex'] == '0xc0000005'
    assert all(r.get('kind') == 'code-buffer-commit' for r in full)
    last = full[-1]
    assert last['commit_request_end_past_reservation'] and last['reservation_bytes'] == '0x8000000'
    assert int(last['offset'], 16) + 4 * MiB > 128 * MiB
    assert not any(r['commit_request_end_past_reservation'] for r in full[:-1])


def test_control_never_reaches_the_last_four_mib():
    control = records('m42-crash-av2-no-recall.av.jsonl')
    assert json.loads((RUNS / 'm42-crash-av2-no-recall.exit').read_text())['exit_code'] == 0
    commits = [r for r in control if r.get('kind') == 'code-buffer-commit']
    assert control[-1] == {'summary': {'code_buffer_commits': len(commits), 'other': 0}}
    assert max(int(r['offset'], 16) for r in commits) + 4 * MiB <= 128 * MiB


def test_fixed_reproducer_completes_power_off():
    assert json.loads((RUNS / 'm42-crash-fixed-full.exit').read_text())['exit_code'] == 0
    log = (RUNS / 'm42-crash-fixed-full.log').read_text(encoding='utf-8', errors='replace')
    assert log.count('x100t_dev.code_buffer_commit: fault') == 1
    assert records('m42-crash-fixed-full.av.jsonl')[-1]['summary']['other'] == 0


# ---------------- film compatibility ----------------
def test_compatibility_shape_comes_from_the_reader():
    c = json.loads((PROV / 'compatibility.json').read_text())
    assert c['shape'] == dict(input_offsets=['0x0', '0x90', '0x18'], inputs=3, rows=1, columns=12, header=2, evaluator='#0x8b5aec')
    assert c['x70_shape']['rows'] == 2 and c['x70_shape']['columns'] == 13
    assert c['rules_bytes'] == 48 and c['conditions'] == [[4, 6]]
    assert c['film_keys'] == [1, 3, 11, 12, 5, 7, 8, 9, 10, 13]


def test_installed_added_films_follow_the_stock_rule_and_card_films_are_untouched():
    films = {f['film']: f for f in json.loads((PROV / 'compatibility.json').read_text())['films']}
    for film in (1, 3, 5, 7, 8, 9, 10, 11, 12, 13):
        assert (films[film]['stock_under_condition'], films[film]['stock_otherwise']) == (0, film)
    for film in range(14, 24):
        assert films[film]['stock_under_condition'] == film
        assert (films[film]['installed_under_condition'], films[film]['installed_otherwise']) == (0, film)
    for film in (200, 215):
        assert films[film]['installed_under_condition'] == film


# ---------------- image outputs ----------------
def test_film_choice_changes_decoded_pixels_and_repeats_exactly():
    groups = json.loads((PROV / 'image_outputs.json').read_text())
    group = next(g for g in groups if g.get('reference') == 'cf-provia')
    runs = {r['run']: r for r in group['runs']}
    for name, film in (('cf-eterna', 14), ('cf-ref15', 15), ('rec-bad-ref', 20)):
        assert runs[name]['fsim'] == film and runs[name]['mean_abs_diff_vs_reference'] > 10
    assert runs['cf-eterna']['pixel_sha256'] == runs['rec-missing-ref']['pixel_sha256']
    assert all(r['size'] == [4896, 3264] and r['exif_color_space'] == 1 for g in groups for r in g['runs'])
