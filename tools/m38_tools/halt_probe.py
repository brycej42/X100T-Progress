# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 4: the native access violation at power-off (M37: mod loaded; C1 changed to PROVIA and saved; recall C1;
shot; --halt). Runs still_effects unchanged except for its power-off loop, which this script replaces by the same loop
(hold one virtual second at a time in 2,000,000-instruction runs, as first_start.hold does) that also appends one JSON
line per run to TRACE before running it: second, instructions, ticks, each core's PC, the mod's
store words (x100t_fx_store: load pending, save pending, state 0 idle/1 loading/2 saving, statuses, counts, enabled)
and the SD card's present/busy flags. Lines are flushed and synced,
so the last line names the run in which the process died. Before power-off it records, read only, the installed mod
code against the built binary (text and rodata must be unchanged), the mod's state words, each core's SP and the
seven hooked words. Nothing feeds back into emulation. Emulator only; no camera.

Usage: python -X faulthandler reports/m38_tools/halt_probe.py TRACE.jsonl -- <still_effects arguments>"""
import hashlib
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
from x100t_dev import still_effects as SE  # noqa: E402
from x100t_dev.first_start import TICKS_PER_SECOND, modes  # noqa: E402
from tools.emulator.prepare.card import CardFiles  # noqa: E402

STOP_MARKERS = ('supply off',)
# Optional: from this instruction count on, run in FINE_STEP-instruction steps (to narrow a fault inside one chunk).
FINE_FROM = int(os.environ['X100T_PROBE_FINE_FROM']) if os.environ.get('X100T_PROBE_FINE_FROM') else None
FINE_STEP = int(os.environ.get('X100T_PROBE_FINE_STEP', '10000'))
# Optional second stage: from FINE2_FROM on (reached in FINE_STEP steps), run in FINE2_STEP steps.
FINE2_FROM = int(os.environ['X100T_PROBE_FINE2_FROM']) if os.environ.get('X100T_PROBE_FINE2_FROM') else None
FINE2_STEP = int(os.environ.get('X100T_PROBE_FINE2_STEP', '1'))


def text_span(elf):
    """Start and end of the loaded .text and .rodata (the linker script places them first, from CODE)."""
    out = subprocess.run([str(SE.LLVM / 'llvm-readelf.exe'), '-S', '-W', str(elf)], check=True, capture_output=True, text=True).stdout
    end = 0
    for line in out.splitlines():
        parts = line.replace('[ ', '[').split()
        if len(parts) > 6 and parts[1] in ('.text', '.rodata'):
            end = max(end, int(parts[3], 16) + int(parts[5], 16))
    return SE.CODE, end


def integrity(board):
    if not (SE.WORK / 'fx.elf').exists():         # --control: nothing was built or installed
        return dict(mod='not built (control)', slot_site_words={hex(s): hex(SE.u32(board, s)) for s in SLOT_SITES})
    start, end = text_span(SE.WORK / 'fx.elf')
    built = (SE.WORK / 'fx.bin').read_bytes()[:end - start]
    live = bytes(board.inspect_memory(start, end - start))
    diffs = [start + i for i in range(len(built)) if built[i] != live[i]]
    sps = []
    for core in range(len(board.cpus)):
        try:
            sps.append(hex(board._native.reg_read(core, 'sp')))
        except Exception as error:          # read only; an unsupported name is recorded, not guessed
            sps.append('unavailable: %s' % str(error)[:80])
    return dict(text=[hex(start), hex(end)], text_bytes=end - start, text_sha256=hashlib.sha256(live).hexdigest(),
                text_equal_to_build=not diffs, text_diffs=[hex(a) for a in diffs[:32]], text_diff_count=len(diffs),
                state_words=bytes(board.inspect_memory(SE.STATE, 0x100)).hex(), sps=sps,
                slot_site_words={hex(s): hex(SE.u32(board, s)) for s in SLOT_SITES})


def traced_run_to_halt(trace_path):
    def run_to_halt(rec, limit_seconds=900):
        board, seen = rec.board, []
        card = CardFiles.for_board(board)
        (Path(trace_path).with_suffix('.integrity.json')).write_text(json.dumps(integrity(board), indent=1))
        with open(trace_path, 'w') as trace:
            for second in range(limit_seconds):
                try:
                    deadline = board.virtual_ticks + int(TICKS_PER_SECOND)
                    while board.virtual_ticks < deadline:
                        fine = FINE_FROM is not None and board.instructions >= FINE_FROM
                        cores = board.execution_boundary()[3]
                        pcs = [hex(r[0]) for r in cores]
                        store = list(struct.unpack('<8I', bytes(board.inspect_memory(SE.STATE + 0x540, 32))))
                        sd = card.state()
                        row = [second, board.instructions, board.virtual_ticks, pcs, store, [sd.get('present'), sd.get('busy')]]
                        if fine:            # every boundary register the observation returns, per core
                            row.append([[hex(v) if isinstance(v, int) else v for v in r] for r in cores])
                        trace.write(json.dumps(row) + '\n')
                        trace.flush()
                        os.fsync(trace.fileno())
                        step = FINE_STEP if fine else 2_000_000
                        if FINE2_FROM is not None and board.instructions >= FINE2_FROM:
                            step = FINE2_STEP
                            # The emulator's own device observation before each final step (read only).
                            Path('%s.state-%d.json' % (trace_path, board.instructions)).write_text(board._native.state())
                        board.run(step)
                except Exception as error:
                    text = str(error)
                    if any(m in text or m in str(board.failure) for m in STOP_MARKERS):
                        return dict(kind='supply-off', second=second, modes=seen, message=text[:200])
                    return dict(kind='refused', second=second, modes=seen, message=text[:400])
                row = modes(board)
                if not seen or seen[-1][2:] != [row['ui'], row['system']]:
                    seen.append([second, row['instructions'], row['ui'], row['system']])
                    print(seen[-1], flush=True)
                pcs = [registers[0] for registers in board.execution_boundary()[3]]
                if SE.power_cycle.STOP in pcs:
                    return dict(kind='stock-halt', second=second, modes=seen, pcs=[hex(pc) for pc in pcs])
        return dict(kind='timeout', modes=seen)
    return run_to_halt


SLOT_SITES = tuple(SE.SLOT_ICON_SITES)


def main():
    split = sys.argv.index('--')
    trace = sys.argv[1]
    if os.environ.get('X100T_PROBE_M37_HOOKS'):     # the M37 configuration: the seven slot-list sites stay stock
        SE.SLOT_ICON_SITES = ()
    SE.run_to_halt = traced_run_to_halt(trace)
    sys.argv = [sys.argv[0]] + sys.argv[split + 1:]
    SE.main()


if __name__ == '__main__':
    main()
