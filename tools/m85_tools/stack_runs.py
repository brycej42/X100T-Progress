# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 7 (X100T_M85_TASK_STACK.md; copied from M84's stack_runs.py): task-stack high-water marks from stock's
own stack fill, read passively.

Stock creates each task with its stack filled with the task id byte, and checks the lowest 16 bytes (FUN_009c71c0:
four words equal to the id in every byte). The kernel's creation records (0x59af0, 0x28 bytes per task: entry +8,
priority less one +0xc, stack size +0x10, stack base +0x14, id +0x20) give each stack's bounds
(m60/qual80/m84-stk-tasks2). After a run, the bytes from a stack's base that still hold the id byte are the part of
the stack nothing has written since boot: the high-water mark, IRQ frames on that stack included. The still pass runs on
task 27 (entry 0x982104, priority 9, stack 0xD7DF00-0xD7EB00); M82 measured its entry SP, 0xD7E9C8.

Every run reads all task stacks (0xD65300-0xDB3B00) once, after the run (--peek); nothing is written or fed back.
B-28 repair (M85): M84's bkt and rawconv runs inherited two flags from M83's every-effect drive that do not belong
to those workflows: --chart (the host writes the reference chart into the plane after the third warp-source write of a
single capture: a bracket press never reaches that wait, "Warp source written 0 times only") and no --face-empty (the
declared empty face result that bracket frames wait for, M74). Every M85 run drops --chart and feeds the camera-side
scene instead (--film-scene 1: the sensor, so every development of every workflow sees the same input), and the
bracket and continuous runs add --face-empty.

Runs (the approved runner; the proposed default: Thumb-2 for the four management files, playback hooks on):

  plain      no effects, FINE L 3:2, one shot                          (capture)
  every      M83's every-effect drive (m83-probe-stkb-arm without its watch): every effect, VIGNETTE and SMOOTH SKIN
             STRONG, DATE STAMP; FINE L 3:2 (the largest JPEG), one shot
  ultra      every, at ULTRAFINE L 3:2
  raw        every, at FINE+RAW L 3:2
  bkt        every, FILM SIMULATION BKT: one press, three frames
  drbkt      every, DYNAMIC RANGE BKT: one press, three acquisitions
  cont       every, CONTINUOUS (DRIVE row 1), the shutter held 1.5 s
  stacked    every, FILM SIMULATION BKT pressed three times (repeated stacked captures)
  repeat     every, three shots
  rawconv    raw, then RAW CONVERSION of the RAF in playback with the same settings (native keys)
  every-arm  every, in the ARM reference build
  rawconv-plain  FINE+RAW L 3:2 without effects, then RAW CONVERSION (separates an effect-dependent decoder stop from
             the route; rawconv stops with "JPEG marker prefix is invalid" in M84 and M85)
  every-oz   every, in the -Oz candidate (section 9: -Oz on the cold non-pixel files, scan_run.py OZ_COLD=1)
  bkt-oz     bkt, in the -Oz candidate
  control    no mod at all (--control), FINE L 3:2, one shot

    python reports/m85_tools/stack_runs.py run NAME [NAME ...]    (outputs reports/custom-run/m85-stk-NAME)
    python reports/m85_tools/stack_runs.py measure                (-> reports/m85-prov/stack/high-water.json)"""
import json
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m85_tools.probe import argv, launch, recorded  # noqa: E402

RUNS = DEV / 'reports/custom-run'
QUAL = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
FOUR = 'x100t_fx_recipes.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_profiles.c'
STACKS = (0xD65300, 0xDB3B00)
OWNER, PASS_ENTRY_SP = 27, 0xD7E9C8
FINE, ULTRA, RAW = ('OPEN FILMROW UP UP EXE_M EXE_M EXIT', 'OPEN FILMROW UP UP EXE_M DOWN DOWN DOWN DOWN DOWN EXE_M EXIT',
                    'OPEN FILMROW UP UP EXE_M DOWN DOWN EXE_M EXIT')
L32 = 'OPEN FILMROW UP UP UP EXE_M EXE_M EXIT'
BKT = 'DRIVE WAIT1 DOWN DOWN DOWN DOWN EXE_M WAIT1'
DRBKT = 'DRIVE WAIT1 ' + 'DOWN ' * 6 + 'EXE_M WAIT1'
CONT = 'DRIVE WAIT1 DOWN EXE_M WAIT1'
CONVERT = 'K_PLAY WAIT3 EXE_M WAIT2 EXE_M WAIT3 K_Q WAIT5 EXE_M WAIT60'


def every_drive():
    drive = recorded('m83-probe-stkb-arm')
    flags = argv(drive)
    d = json.loads((RUNS / 'm83-probe-stkb-arm' / 'run.json').read_text())['arguments']['drive']
    assert d.startswith(FINE + ' ' + L32 + ' ') and d.endswith(' WATCH:d7d9c8:d7e3a8'), d[-60:]
    for flag in ('--peek', '--between'):          # M83's kernel peek and its WATCH_STOP; this run peeks the stacks
        i = flags.index(flag)
        del flags[i:i + 2]
    flags.remove('--chart')                       # B-28: the host chart belongs to single captures only
    # M85: the sparse card bound (--card-budget, sectors) for every run; the first rawconv stopped on the default bound
    # (m59-experimental/m85/attempts/stack-rawconv-card-budget)
    return flags + ['--film-scene', '1', '--card-budget', '400000'], d[:-len(' WATCH:d7d9c8:d7e3a8')]


def jobs():
    flags, every = every_drive()
    effects = every[len(FINE + ' ' + L32 + ' '):]
    plain_flags = [f for f in flags]
    return {
        'plain': (plain_flags, f'{FINE} {L32}', [], {}),
        'every': (flags, every, [], {}),
        'ultra': (flags, f'{ULTRA} {L32} {effects}', [], {}),
        'raw': (flags, f'{RAW} {L32} {effects}', [], {}),
        'bkt': (flags, f'{every} {BKT}', ['--after', '60', '--face-empty'], {}),
        'drbkt': (flags, f'{every} {DRBKT}', ['--after', '90', '--face-empty'], {}),
        'cont': (flags, f'{every} {CONT} BURST1.5', ['--after', '60', '--face-empty'], {}),
        'stacked': (flags, f'{every} {BKT}', ['--after', '60', '--face-empty', '--shots', '3'], {}),
        'repeat': (flags, every, ['--shots', '3'], {}),
        'rawconv': (flags, f'{RAW} {L32} {effects}', ['--between', CONVERT], {}),
        'every-arm': (flags, every, [], {'arm': True}),
        'rawconv-plain': (plain_flags, f'{RAW} {L32}', ['--between', CONVERT], {}),
        'every-oz': (flags, every, [], {'oz': True}),
        'bkt-oz': (flags, f'{every} {BKT}', ['--after', '60', '--face-empty'], {'oz': True}),
        'control': (plain_flags, f'{FINE} {L32}', ['--control'], {}),
    }


def run(name):
    flags, drive, extra, options = jobs()[name]
    peek = PROV / 'stack' / 'peek-stacks.json'
    peek.parent.mkdir(parents=True, exist_ok=True)
    if not peek.exists():
        peek.write_bytes(json.dumps([[hex(STACKS[0]), hex(STACKS[1] - STACKS[0])]]).encode() + b'\n')
    env = dict(X100T_THUMB='ARM' if options.get('arm') else FOUR)
    env['X100T_PLAYBACK'] = '1'
    if options.get('oz'):
        env.update(OZ_COLD='1', SCAN='1')
    out = flags + ['--drive', drive, '--peek', str(peek)] + extra
    return name, launch('m85-stk-' + name, out, env)


def tasks():
    """The kernel's creation records, as m84-stk-tasks2 read them: id -> (entry, priority, size, base)."""
    report = json.loads((QUAL / 'm84-stk-tasks2' / 'report.json').read_text())
    info = bytes.fromhex(report['peeks'][0]['bytes'])
    out = {}
    for i in range(len(info) // 0x28):
        w = struct.unpack_from('<10I', info, i * 0x28)
        if w[4] >= 0x100 and STACKS[0] <= w[5] < STACKS[1]:
            out[w[8]] = dict(entry=hex(w[2]), priority=w[3] + 1, size=w[4], base=hex(w[5]))
    return out


def untouched(memory, tid, base, size):
    seg = memory[base - STACKS[0]:base - STACKS[0] + size]
    n = 0
    while n < size and seg[n] == tid & 0xff:
        n += 1
    return n


def measure():
    table = tasks()
    out = dict(tasks=table, owner=OWNER, pass_entry_sp=hex(PASS_ENTRY_SP), runs={})
    qual_fill = json.loads((QUAL / 'm84-stk-fill' / 'report.json').read_text())['peeks']
    sources = {'stock-boot (experimental runner, stage A)': bytes.fromhex(qual_fill[0]['bytes']),
               'stock-shot (experimental runner, stage A)': bytes.fromhex(qual_fill[1]['bytes'])}
    for name in jobs():
        p = RUNS / f'm85-stk-{name}' / 'run.json'
        if p.exists():
            r = json.loads(p.read_text())
            if r.get('peek') and not r.get('failure'):         # a failed run's fill is not that workflow's
                sources[name] = bytes.fromhex(r['peek'][hex(STACKS[0])])
            out['runs'][name] = dict(failure=r.get('failure'), photos=len(r.get('photos') or []),
                                     code_bytes=r.get('code_bytes'))
    for label, memory in sources.items():
        rows = {}
        for tid, t in table.items():
            base, size = int(t['base'], 16), t['size']
            free = untouched(memory, tid, base, size)
            rows[tid] = dict(untouched=free, used=size - free, lowest_written=hex(base + free))
        owner = rows[OWNER]
        out.setdefault('high_water', {})[label] = dict(
            owner=owner, owner_guard_intact=memory[0xD7DF00 - STACKS[0]:0xD7DF10 - STACKS[0]] == bytes([OWNER]) * 16,
            owner_below_pass_entry=PASS_ENTRY_SP - int(owner['lowest_written'], 16),
            tasks={tid: row['used'] for tid, row in rows.items()})
    target = PROV / 'stack' / 'high-water.json'
    target.write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for label, h in out['high_water'].items():
        o = h['owner']
        print(f"{label:45s} task 27 used {o['used']:5d} B, lowest written {o['lowest_written']}, untouched above the "
              f"base {o['untouched']:5d} B, guard {'intact' if h['owner_guard_intact'] else 'BROKEN'}")


def main():
    if sys.argv[1] == 'run':
        names = sys.argv[2:]
        with ThreadPoolExecutor(len(names)) as pool:
            for name, code in pool.map(run, names):
                print(name, code, flush=True)
    else:
        measure()


if __name__ == '__main__':
    main()
