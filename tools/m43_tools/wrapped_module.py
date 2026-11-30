# SPDX-License-Identifier: GPL-2.0-or-later
"""M43: run a Python module (python -m style) under M42's observe-only fault recorder (reports/m42_tools/av_wrap.py),
so every access violation is classified at fault time: Unicorn code-buffer commits, and anything else with its
registers and module offset. Nothing is handled or suppressed.

Usage: python -X faulthandler wrapped_module.py RECORD.jsonl MODULE [ARGS ...]"""
import os
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'm42_tools'))
import av_wrap  # noqa: E402


@av_wrap.HANDLER
def code_site(pointers):
    """M43: for every access violation, the faulting instruction's module and offset (av_wrap's commit records do
    not carry them). Observe only."""
    r = pointers.contents.ExceptionRecord.contents
    if r.ExceptionCode == av_wrap.ACCESS_VIOLATION:
        name, offset = av_wrap.module_of(r.ExceptionAddress or 0)
        os.write(av_wrap.record_fd, (__import__('json').dumps(dict(
            kind='fault-site', pc=hex(r.ExceptionAddress or 0), module=name, module_offset=hex(offset) if offset is not None else None,
            access=r.ExceptionInformation[0], address=hex(r.ExceptionInformation[1]))) + '\n').encode())
    return 0


def main():
    av_wrap.record_fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_BINARY)
    assert av_wrap.k32.AddVectoredExceptionHandler(1, av_wrap.handler)
    assert av_wrap.k32.AddVectoredExceptionHandler(1, code_site)
    module = sys.argv[2]
    sys.argv = [module] + sys.argv[3:]
    try:
        runpy.run_module(module, run_name='__main__', alter_sys=True)
    finally:
        os.write(av_wrap.record_fd, ('{"summary": %s}\n' % __import__('json').dumps(av_wrap.counts)).encode())
        os.close(av_wrap.record_fd)


if __name__ == '__main__':
    main()
