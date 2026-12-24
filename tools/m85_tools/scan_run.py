# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 (copied from M84 B-15; X100T_M85_FRAMING.md): the approved still_effects runner with a passive display-state recorder. Every
SHOW also writes OUTPUT/scanout-NAME.json: the scanout metadata the emulator reports for the panel pipe and its main
path (canvas, video window, graphics windows with origin, size, scale, alpha and enable state). The metadata is read
with pixels=False, which advances no guest time; nothing feeds back into emulation.

    python -m x100t_dev.launch -- reports/m85_tools/scan_run.py --output reports/custom-run/m85-... (still_effects flags)
"""
import json
import os
import sys
from pathlib import Path

from x100t_dev import rec_film, still_effects, test_chart

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import framing_chart  # noqa: E402

# M85: CHART=1 replaces the declared scene with framing_chart's (pass --film-scene 1). EVF=1 also captures display
# instance 0 (the finder) for every SHOW: OUTPUT/NAME-evf-panel.png, NAME-evf-main.png and its scanout metadata.
if os.environ.get('CHART') == '1':
    test_chart.film_scene = framing_chart.scene
FINDER = 0

# M85 section 9: OZ_COLD=1 builds the M84 -Oz candidate: -Oz also on the cold non-pixel files below (every pixel engine
# keeps its level), as reports/m84_tools/build_matrix.py's "oz" level does, by the same module-level change.
OZ_COLD = ('x100t_fx_memory.c', 'x100t_shape.c', 'x100t_text_entry.c', 'x100t_playback.c', 'x100t_raf_geometry.c',
           'record_memory.c', 'setting.c')
if os.environ.get('OZ_COLD') == '1':
    still_effects.SIZE_OPTIMIZED = still_effects.SIZE_OPTIMIZED | frozenset(OZ_COLD)
    still_effects.THUMB_ALLOWED = still_effects.SIZE_OPTIMIZED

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
    if os.environ.get('EVF') == '1':
        for label, query in (('evf_panel', self.board.scanout), ('evf_main', self.board.scanout_main)):
            try:
                frame = query(FINDER, png=True)
                states[label] = None if frame is None else frame.state
                if frame is not None and getattr(frame, 'png', None):
                    (self.output / f'{name}-{label.replace("_", "-")}.png').write_bytes(frame.png)
            except Exception as error:
                states[label] = dict(error=str(error)[:400])
    (self.output / f'scanout-{name}.json').write_bytes(json.dumps(states, indent=1, default=str).encode())
    return row


rec_film.Rec.capture = capture

# M85 B-27: SEQ=1 also keeps every CALLS observation in order (point, lr, r0-r3, virtual tick, instruction count) and
# writes them to OUTPUT/call-sequence.json at exit. It wraps the observer the runner installs; it returns what that
# observer returns, so nothing feeds back into emulation.
if os.environ.get('SEQ') == '1':
    import atexit
    from fujimod.emulator import registers as REG
    from tools.emulator.prepare.exr2 import RuntimeBoard

    SEQUENCE, OUTPUT = [], {}
    REGS = (REG.R0, REG.R1, REG.R2, REG.R3, REG.LR)

    def _get(self):
        return self.__dict__.get('_m85_observer')

    def _set(self, observer):
        if observer is None:
            self.__dict__['_m85_observer'] = None
            return

        def recorded(cpu, core, pc, inner=observer, board=self):
            r0, r1, r2, r3, lr = (cpu.reg_read(x) for x in REGS)
            SEQUENCE.append([hex(pc), hex(lr & ~1), hex(r0), hex(r1), hex(r2), hex(r3), board.virtual_ticks,
                             board.instructions])
            return inner(cpu, core, pc)
        self.__dict__['_m85_observer'] = recorded

    RuntimeBoard.instruction_observer = property(_get, _set)
    OUTPUT['dir'] = Path(sys.argv[sys.argv.index('--output') + 1])
    atexit.register(lambda: (OUTPUT['dir'] / 'call-sequence.json').write_bytes(
        json.dumps(SEQUENCE).encode()) if OUTPUT['dir'].exists() else None)

if __name__ == '__main__':
    sys.exit(still_effects.main())
