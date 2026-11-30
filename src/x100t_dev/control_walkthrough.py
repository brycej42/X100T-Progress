# SPDX-License-Identifier: GPL-2.0-or-later
"""Run a stock walkthrough without writing shared progress records.

Everything is Jake's walkthrough except the two record-writing calls, which are
replaced in this process so tracked files stay unchanged.
"""
from contextlib import nullcontext
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from emulator.viewer import live_view, shutter
from tools.bringup import progress
from tools.emulator_workflow import scene
from tools.walkthroughs import __main__ as walkthroughs
from tools.walkthroughs.stock import runner

from . import release_trace

real_run = subprocess.run
TRACE = Path(__file__).resolve().parents[2] / 'reports/x70-release-trace.json'
SCENE = Path(__file__).resolve().parents[2] / 'reports/scene-bars.png'
real_load_scene = scene.load_scene


def bars_scene(board, _asset):
    """The same declared synthetic scene the X100T runs use."""
    return real_load_scene(board, SCENE)


def filtered(command, *args, **kwargs):
    if isinstance(command, (list, tuple)) and 'tools.bringup.progress' in command:
        return subprocess.CompletedProcess(command, 0)
    return real_run(command, *args, **kwargs)


class RecPage(dict):
    """Screen labels need the X70 corpus; the shutter path does not read them."""
    def get(self, _key, default=None):
        return 'UILIB_SUB_SCR_RECSTART'


def traced_shutter(board, stage, word, wait_until, capture, **_options):
    """The working stage sequence, sampled; stops the guide after the comparison window."""
    trace = release_trace.Trace(board, 'x70-110')
    trace.sample()
    trace.mark('half')
    stage('half_press')
    trace.run(3.0)
    trace.mark('full')
    board.end_mmio_watch()   # replaces the walkthrough's still-command observer for this trace
    trace.watch()
    stage('full_press')
    trace.run(0.6)
    trace.unwatch()
    trace.run(3.4)
    trace.mark('released')
    stage('released')
    trace.run(2.0)
    trace.save(TRACE)
    raise RuntimeError('Trace captured')


def main():
    target, feature, output = sys.argv[1:4]
    if not SCENE.exists():
        from .two_boot import bars
        bars().save(SCENE)
    with patch.object(progress, 'record_stock', lambda *a, **k: None),          patch.object(scene, 'load_scene', bars_scene),          patch.object(shutter, 'physical_shutter', traced_shutter),          patch.object(live_view, 'pages', lambda _firmware: RecPage()), \
         patch.object(runner.subprocess, 'run', filtered),          patch.object(walkthroughs, 'walkthrough_time_limit', nullcontext):  # SIGPROF does not exist on Windows
        raise SystemExit(runner.run(target, [feature], Path(output)))


if __name__ == '__main__':
    main()
