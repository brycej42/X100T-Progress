# SPDX-License-Identifier: GPL-2.0-or-later
"""Jake's X70 playback walkthrough, as a control. No progress records are written."""
from contextlib import nullcontext
from pathlib import Path
import sys
from unittest.mock import patch

from emulator.viewer import live_view
from tools.bringup import progress
from tools.emulator_workflow import scene
from tools.walkthroughs import __main__ as walkthroughs
from tools.walkthroughs.stock import runner

from .control_walkthrough import RecPage, SCENE, bars_scene, filtered


def main():
    target, feature, output = sys.argv[1:4]
    with patch.object(progress, 'record_stock', lambda *a, **k: None), patch.object(scene, 'load_scene', bars_scene), \
         patch.object(live_view, 'pages', lambda _firmware: RecPage()), patch.object(runner.subprocess, 'run', filtered), \
         patch.object(walkthroughs, 'walkthrough_time_limit', nullcontext):
        raise SystemExit(runner.run(target, [feature], Path(output)))


if __name__ == '__main__':
    main()
