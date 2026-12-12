# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: the end-record writer refuses logs that the sealing step is still writing (the M70 empty-log seal,
X100T_M71_HANDOFF.md). Disposable fixtures only; no record is written."""
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports'))
from m71_tools.write_end_record import check_inputs  # noqa: E402


def test_the_seals_own_empty_write_log_is_refused(tmp_path):
    log = tmp_path / 'm70-end-write.log'
    log.write_bytes(b'')                                   # what the shell's redirection had created
    with pytest.raises(SystemExit, match='m70-end-write.log'):
        check_inputs([log])


def test_a_nonempty_write_log_is_still_refused(tmp_path):
    log = tmp_path / 'm71-end-write.log'
    log.write_bytes(b'5125 files hashed\n')
    with pytest.raises(SystemExit):
        check_inputs([log])


def test_any_empty_log_is_refused_and_finished_logs_and_other_files_pass(tmp_path):
    empty = tmp_path / 'run.log'
    empty.write_bytes(b'')
    with pytest.raises(SystemExit, match='run.log'):
        check_inputs([empty])
    done = tmp_path / 'pytest.log'
    done.write_bytes(b'3380 passed\n')
    other = tmp_path / 'empty.json'
    other.write_bytes(b'')
    check_inputs([done, other])
