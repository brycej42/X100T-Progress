# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 §1: reconcile M83's two whole-suite counts (X100T_M84_BASELINE.md).

M83's Thumb run (reports/m83-prov/thumb/thumb-regress.log, 3,678 passed) ran before its final ARM regression
(reports/m83-prov/final/pytest.log, 3,687 passed). The Thumb run's start is its log's modification time minus its
duration. A test file last modified before that start was the same in both runs. The two files modified later are
examined: test_m77_naming_and_builds.py (assertions only: its test count equals M82's sealed copy) and
test_m83_evidence.py, whose tests are dated from the session log of the M83 work (the time each `def test_` first
appeared in an edit, UTC). Writes reports/m84-prov/baseline/inventory-reconciliation.json."""
import ast
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the guard)

# First appearance of each test in an edit (session log, UTC). The Thumb run is dated below from its own log.
EVIDENCE_TESTS = {
    'test_kernel_status_writes_are_stock_and_the_correction_only_widens_the_mask': '2026-12-17T07:22:40',
    'test_kernel_words_read_natively_per_state': '2026-12-17T07:22:40',
    'test_noise_reduction_field_is_one_word_at_0x48c': '2026-12-17T07:22:40',
    'test_drive_root_and_capture_counter': '2026-12-17T07:22:40',
    'test_build_matrix_and_mem_review': '2026-12-17T07:22:40',
    'test_smooth_skin_portraits_keep_tone_and_detail': '2026-12-17T07:22:40',
    'test_inventory_ledger_and_blockers_move_to_m83_without_class_changes': '2026-12-17T09:01:07',
    'test_resize_outputs_keep_aspect_and_exif': '2026-12-17T09:01:22',
    'test_stock_s_sizes_develop_to_l_3_2': '2026-12-17T09:01:22',
    'test_mixed_card_stock_frames_match_stock': '2026-12-17T09:01:22',
    'test_thumb_image_stores_come_from_thumb_code': '2026-12-18T21:59:30',
    'test_m81_resize_set_reruns_match_m81': '2026-12-18T22:37:35',
    'test_protect_blocks_erase_and_unprotect_allows_it': '2026-12-18T22:37:35',
    'test_mixed_cards_match_stock_except_added_frames_and_survive_a_power_cycle': '2026-12-18T22:37:35',
    'test_malformed_identity_and_missing_pairs': '2026-12-18T22:37:35',
}


def count(src):
    n = 0
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith('test_'):
            k = 1
            for d in node.decorator_list:
                if isinstance(d, ast.Call) and getattr(d.func, 'attr', '') == 'parametrize':
                    k *= len(d.args[1].elts)
            n += k
    return n


def main():
    log = DEV / 'reports/m83-prov/thumb/thumb-regress.log'
    text = log.read_text(encoding='utf-8', errors='replace')
    seconds = float(re.search(r'(\d+) passed in ([\d.]+)s', text).group(2))
    passed = int(re.search(r'(\d+) passed in', text).group(1))
    end = datetime.fromtimestamp(log.stat().st_mtime, timezone.utc)
    start = end - timedelta(seconds=seconds)
    final = int(re.search(r'(\d+) passed in', (DEV / 'reports/m83-prov/final/pytest.log').read_text()).group(1))
    later = sorted(p.relative_to(DEV).as_posix() for p in (DEV / 'tests').glob('*.py')
                   if datetime.fromtimestamp(p.stat().st_mtime, timezone.utc) > start)
    ev = DEV / 'tests/test_m83_evidence.py'
    names = [n.name for n in ast.parse(ev.read_text(encoding='utf-8')).body
             if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
    assert sorted(names) == sorted(EVIDENCE_TESTS), 'evidence test list differs from the file'
    before = [n for n in names if EVIDENCE_TESTS[n] < start.strftime('%Y-%m-%dT%H:%M:%S')]
    after = [n for n in names if n not in before]
    man = {l.split(' *')[1][2:]: l.split()[0] for l in (DEV / 'records/m82-end/sources.sha256').read_text().splitlines()}
    f = 'tests/test_m77_naming_and_builds.py'
    m77 = dict(m82_sealed=count((DEV / 'records/m82-end/objects' / man[f][:2] / man[f]).read_text(encoding='utf-8')),
               now=count((DEV / f).read_text(encoding='utf-8')))
    out = dict(thumb=dict(passed=passed, seconds=seconds, start_utc=start.isoformat(), end_utc=end.isoformat()),
               final_arm=final, difference=final - passed, files_modified_after_thumb_start=later,
               test_m77_naming_and_builds_counts=m77, evidence_tests_at_thumb_run=before,
               evidence_tests_added_after=after, reconciled=(final - passed == len(after) and m77['m82_sealed'] == m77['now']
                                                            and set(later) <= {f, 'tests/test_m83_evidence.py'}))
    (PROV / 'baseline').mkdir(parents=True, exist_ok=True)
    (PROV / 'baseline/inventory-reconciliation.json').write_bytes((json.dumps(out, indent=1) + '\n').encode())
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
