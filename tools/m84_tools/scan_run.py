# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 B-15 (X100T_M84_FRAMING.md): the approved still_effects runner with a passive display-state recorder. Every
SHOW also writes OUTPUT/scanout-NAME.json: the scanout metadata the emulator reports for the panel pipe and its main
path (canvas, video window, graphics windows with origin, size, scale, alpha and enable state). The metadata is read
with pixels=False, which advances no guest time; nothing feeds back into emulation.

    python -m x100t_dev.launch -- reports/m84_tools/scan_run.py --output reports/custom-run/m84-... (still_effects flags)
"""
import json
import sys

from x100t_dev import rec_film, still_effects

_capture = rec_film.Rec.capture


def capture(self, name):
    row = _capture(self, name)
    states = {}
    for label, query in (('panel', self.board.scanout), ('main', self.board.scanout_main)):
        try:
            frame = query(rec_film.PANEL, pixels=False)
            states[label] = None if frame is None else frame.state
        except Exception as error:      # an unsupported pipe state is recorded, not hidden
            states[label] = dict(error=str(error)[:400])
    (self.output / f'scanout-{name}.json').write_bytes(json.dumps(states, indent=1).encode())
    return row


rec_film.Rec.capture = capture

if __name__ == '__main__':
    sys.exit(still_effects.main())
