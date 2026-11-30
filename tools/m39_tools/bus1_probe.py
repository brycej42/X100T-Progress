# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 Gate 1: the I2C traffic that leads to the power-off refusal at bus1 (secondary controller, 0xfff85040). Runs
still_effects unchanged, but attaches a read-only instruction observer to the board as soon as start_board creates it:

- entry of stock's I2C transfer routine 0x94aa0c: instructions, ticks, lr, r0-r3, the stack argument;
- 0x94abc0, its store of the address byte to the controller's transmit register: r1 (the byte), r2 (the channel);
  for a bus1 address byte other than the declared parts', the APCS frame-pointer backtrace;
- entry of 0x96090c (device 0x0a register 0x0c read-modify-write): lr and its flag.

Each event is one JSON line in EVENTS (flushed). The power-off loop is the original run_to_halt; the probe only records
the instruction count when it starts. At the end the bus1 device's own state is saved (read only). Nothing feeds back
into emulation. Emulator only; no camera.

Usage: python reports/m39_tools/bus1_probe.py EVENTS.jsonl -- <still_effects arguments>"""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
from x100t_dev import still_effects as SE  # noqa: E402

I2C_ENTRY, I2C_ADDRESS_STORE = 0x94aa0c, 0x94abc0
DEVICE_0A_REGISTER_0C = 0x96090c          # reads device 0x0a (table index 8, bus1) register 0x0c, sets/clears bit 4
KNOWN_BUS1_ADDRESS_BYTES = (0x60, 0x61, 0xe4, 0xe5)   # 0x30 and 0x72, the declared bus1 parts, write and read
BUS1_BASE = 0xfff85040


def main():
    split = sys.argv.index('--')
    events_path = Path(sys.argv[1])
    sys.argv = [sys.argv[0]] + sys.argv[split + 1:]
    events = open(events_path, 'w')
    import hashlib
    import fujimod._native as native
    events.write(json.dumps(dict(e='emulator', native=native.__file__,
                                 sha256=hashlib.sha256(Path(native.__file__).read_bytes()).hexdigest())) + '\n')
    original_start, original_halt = SE.start_board, SE.run_to_halt
    holder = {}

    def start_board(*args, **kwargs):
        rec = original_start(*args, **kwargs)
        board = rec.board
        holder['board'] = board
        from fujimod.emulator import registers as REG
        regs = [REG.R0, REG.R1, REG.R2, REG.R3, REG.LR, REG.SP]

        def observe(cpu, core, pc):
            r0, r1, r2, r3, lr, sp = (cpu.reg_read(x) for x in regs)
            if pc == I2C_ENTRY:
                row = dict(e='entry', i=board.instructions, t=board.virtual_ticks, core=core, lr=hex(lr & ~1), r0=r0, r1=hex(r1), r2=hex(r2), r3=r3)
            elif pc == I2C_ADDRESS_STORE:
                row = dict(e='address', i=board.instructions, t=board.virtual_ticks, core=core, byte=hex(r1), channel=r2)
                if r2 == 1 and r1 not in KNOWN_BUS1_ADDRESS_BYTES:
                    row['backtrace'] = backtrace(cpu)
            else:
                row = dict(e='device-0x0a-register-0x0c', i=board.instructions, t=board.virtual_ticks, core=core, lr=hex(lr & ~1), flag=r0)
            events.write(json.dumps(row) + '\n')
        board.instruction_observer = observe
        def backtrace(cpu):
            # APCS frames (push {..., fp, lr}; add fp, sp, #n): [fp] is the saved lr, [fp - 4] the caller's fp.
            fp, frames = cpu.reg_read(REG.R11), []
            for _ in range(16):
                if not 0x1000 <= fp < 0xffff_fff0:
                    break
                saved_lr, saved_fp = struct.unpack('<II', bytes(board.inspect_memory(fp - 4, 8)))[::-1]
                frames.append(hex(saved_lr & ~1))
                if saved_fp <= fp:
                    break
                fp = saved_fp
            return frames
        for core in range(len(board.cpus)):
            board._native.instruction_points(core, [I2C_ENTRY, I2C_ADDRESS_STORE, DEVICE_0A_REGISTER_0C])
        return rec

    def run_to_halt(rec, *args, **kwargs):
        events.write(json.dumps(dict(e='power-off-idle-begins', i=rec.board.instructions, t=rec.board.virtual_ticks)) + '\n')
        events.flush()
        result = original_halt(rec, *args, **kwargs)
        events.write(json.dumps(dict(e='halt', i=rec.board.instructions, t=rec.board.virtual_ticks, result=result)) + '\n')
        try:
            state = json.loads(rec.board._native.state())
            bus1 = [d for d in state['bus']['devices'] if d.get('kind') == 'i2c-controller' and d['state']['engine'].get('base') == BUS1_BASE]
            Path(str(events_path) + '.bus1-state.json').write_text(json.dumps(bus1, indent=1))
        except Exception as error:     # read only; record why it is missing
            Path(str(events_path) + '.bus1-state.json').write_text(json.dumps(dict(unavailable=str(error)[:300])))
        events.flush()
        return result

    SE.start_board, SE.run_to_halt = start_board, run_to_halt
    try:
        SE.main()
    finally:
        events.flush()
        events.close()


if __name__ == '__main__':
    main()
