# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 1: the evidence-classification check (reports/m86_tools/classifications.py) accepts the approved classes
with qualifiers, refuses every label that forced M85's first seal to be withdrawn, and gates publishing and sealing."""
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports'))
from m86_tools import classifications as C  # noqa: E402

WITHDRAWN = DEV.parents[2] / 'm59-experimental/m85/attempts/reports-unapproved-classes'
TABLE = '| # | Question | Class | Answer |\n|---|---|---|---|\n'


@pytest.mark.parametrize('cls', ['VERIFIED', 'PARTIAL', 'HOST-ONLY', 'DEVELOPMENT-ONLY', 'BLOCKED', 'DEFERRED',
                                 'UNEXERCISED', 'VERIFIED (emulator)', 'BLOCKED (B-27)', 'PARTIAL (C4–C6 unexercised)',
                                 'DEVELOPMENT-ONLY (build 11 (opt-in))'])
def test_approved_classes_pass(cls):
    assert C.check(TABLE + f'| 1 | q | {cls} | a |\n') == []


@pytest.mark.parametrize('cls', ['EMULATOR-VERIFIED', 'EMULATOR-OBSERVED', 'EXPERIMENTAL-RUNTIME', 'UNMEASURED',
                                 'NOT IMPLEMENTED', 'NO CLAIM', 'NOT VERIFIED', 'REFERENCE ONLY', 'Verified', '—',
                                 'VERIFIED emulator', 'VERIFIED (a) (b)', 'PARTIALLY'])
def test_other_classes_are_refused(cls):
    assert C.check(TABLE + f'| 1 | q | {cls} | a |\n')


@pytest.mark.parametrize('text', ['Findings (EMULATOR-OBSERVED)', 'Starvation is UNMEASURED.', '**NOT IMPLEMENTED**',
                                  'class: MOSTLY-VERIFIED'])
def test_labels_in_prose_are_refused(text):
    assert C.check(text)


@pytest.mark.parametrize('text', ['NO SAFE REGION VERIFIED. GO/NO-GO: NO-GO.', 'LINE and SEMI-TRANSPARENT modes',
                                  'RAW+JPEG = 1', 'AF-S keeps the band', '`EMULATOR-OBSERVED` in a code span is a quote'])
def test_stock_strings_pass(text):
    assert C.check(text) == []


def test_a_table_without_a_class_column_is_not_checked():
    assert C.check('| # | Run | Result |\n|---|---|---|\n| 1 | x | anything |\n') == []


def test_the_corrected_m85_reports_pass():
    reports = sorted(DEV.glob('X100T_M85_*.md'))
    assert len(reports) == 14 and C.check_files(reports) == []


def test_the_withdrawn_m85_texts_would_have_been_refused():
    texts = sorted(WITHDRAWN.glob('*.md'))
    assert len(texts) == 6
    assert all(C.check_files([t]) for t in texts)


def test_publishing_and_sealing_call_the_check():
    for tool in ('publish_reports.py', 'write_end_record.py'):
        assert 'classifications.check_files(' in (DEV / 'reports/m86_tools' / tool).read_text(encoding='utf-8'), tool
