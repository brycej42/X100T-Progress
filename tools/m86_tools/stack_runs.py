# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 sections 15 and 16 (X100T_M86_TASK_STACK.md, X100T_M86_SCHEDULING.md, X100T_M86_ENDURANCE.md): the approved runner, M86's
proposed default image (framing, playback icons, photo record), every effect on (M85's drive: every effect, VIGNETTE and
SMOOTH SKIN STRONG, DATE STAMP). Every task stack is read once at the end of each run; the readers are the strict ones of
instruments.py, so a counter or a stack that is missing fails the measurement instead of reading as zero.

  every    FINE L 3:2, one shot                          bkt       FILM SIMULATION BKT, one press
  raw      FINE+RAW, one shot                            stacked   FILM SIMULATION BKT, three presses
  short    three mixed cycles (the diagnostic before `endure`)
  endure   twelve mixed cycles: a shot, then in turn MENU in and out, playback in and out, Q in and out, a film change
  ready    `every` with stock's UI dispatcher loop (task 1, 0xf881fc; its loop call at 0xf88434) and the mod's pass bounds
           recorded in order with virtual ticks    ready-stock  the same shot in stock firmware (--control)

    python reports/m86_tools/stack_runs.py run NAME [NAME ...] [--workers N]     (reports/custom-run/m86-stk-NAME)
    python reports/m86_tools/stack_runs.py measure                             (reports/m86-prov/stack/measure.json)"""
import json
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools import instruments as I  # noqa: E402
from m86_tools.b27_runs import FLAGS, FOUR, drive_row  # noqa: E402
from m86_tools.probe import launch  # noqa: E402

RUNS = DEV / 'reports/custom-run'
QUAL = DEV.parents[2] / 'm59-experimental/m60/qual80'
STACKS = (0xD65300, 0xDB3B00)
FINE, RAW = 'OPEN FILMROW UP UP EXE_M EXE_M EXIT', 'OPEN FILMROW UP UP EXE_M DOWN DOWN EXE_M EXIT'
L32 = 'OPEN FILMROW UP UP UP EXE_M EXE_M EXIT'
LOOP, BEGIN, START = 0xf88434, 0x1cb57a4, 0x1cb52f4
POINTS = f'CALLS:{LOOP:x},{BEGIN:x},{START:x}'
# FILM<n> finds the picker from any menu page; OPEN FILMROW fails after an effects setup, which leaves the menu on its own page.
FILM_CHANGE, FILMS = 'FILM', (3, 1)
CYCLE = ('OPEN WAIT1 EXIT WAIT1', 'K_PLAY WAIT3 K_PLAY WAIT2', 'K_Q WAIT1 K_Q WAIT1', FILM_CHANGE)


def effects():
    """Every effect: the tail of M83's recorded every-effect drive (a sealed run, read only)."""
    drive = json.loads((RUNS / 'm83-probe-stkb-arm/run.json').read_text())['arguments']['drive']
    head, tail = f'{FINE} {L32} ', ' WATCH:d7d9c8:d7e3a8'
    assert drive.startswith(head) and drive.endswith(tail)
    return drive[len(head):-len(tail)]


def jobs():
    every = effects()
    mixed = lambda n: ['--shots', str(n), '--between', '|'.join(CYCLE[i % 4] + (f'{FILMS[i // 4 % 2]} WAIT1' if i % 4 == 3 else '') for i in range(n - 1)), '--after', '30']
    return {'every': (f'{FINE} {L32} {every}', ['--after', '20'], {}), 'raw': (f'{RAW} {L32} {every}', ['--after', '30'], {}),
            'bkt': (f'{FINE} {L32} {every} {drive_row(4)}', ['--after', '60'], {}),
            'stacked': (f'{FINE} {L32} {every} {drive_row(4)}', ['--after', '60', '--shots', '3'], {}),
            'short': (f'{FINE} {L32} {every}', mixed(3), {}), 'endure': (f'{FINE} {L32} {every}', mixed(12), {}),
            'ready': (f'{FINE} {L32} {every} {POINTS}', ['--after', '20', '--between', 'CALLS_STOP'], dict(SCAN='1', SEQ='1')),
            'ready-stock': (f'{FINE} {L32} {POINTS}', ['--after', '20', '--between', 'CALLS_STOP', '--control'], dict(SCAN='1', SEQ='1'))}


def run(name):
    drive, extra, env = jobs()[name]
    (PROV / 'stack').mkdir(parents=True, exist_ok=True)
    peek = PROV / 'stack/peek-stacks.json'
    if not peek.exists():
        peek.write_bytes(json.dumps([[hex(STACKS[0]), hex(STACKS[1] - STACKS[0])]]).encode() + b'\n')
    env = dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', X100T_FRAMING='1', X100T_PLAYBACK_ICONS='1', X100T_PHOTO_RECORD='1', **env)
    return name, launch('m86-stk-' + name, FLAGS + ['--drive', f'WAIT1 {drive}', '--peek', str(peek)] + extra, env)


def tasks():
    """The kernel's creation records (M84's run m84-stk-tasks2): id -> entry, priority, size, base."""
    info = bytes.fromhex(json.loads((QUAL / 'm84-stk-tasks2/report.json').read_text())['peeks'][0]['bytes'])
    out = {}
    for i in range(len(info) // 0x28):
        w = struct.unpack_from('<10I', info, i * 0x28)
        if w[4] >= 0x100 and STACKS[0] <= w[5] < STACKS[1]:
            out[w[8]] = dict(entry=hex(w[2]), priority=w[3] + 1, size=w[4], base=w[5])
    return out


def ready_wait(name):
    """While the mod's pass (or stock's same interval) runs, from an encode's start (START, where the pass is hooked)
    to its begin (BEGIN, the hardware request): how often the UI dispatcher looped and the longest gap between two loops,
    in virtual ticks. A first version paired them the other way round and so missed the pass."""
    path = RUNS / f'm86-stk-{name}/call-sequence.json'
    if not path.exists():
        raise I.Unmeasured(f'{name}: no call sequence')
    seq = [(int(r[0], 16), r[6]) for r in json.loads(path.read_text())]
    loops = [t for p, t in seq if p == LOOP]
    if not loops:
        raise I.Unmeasured(f'{name}: the dispatcher loop was never observed')
    windows, begin = [], None
    for point, tick in seq:
        if point == START:
            begin = tick
        elif point == BEGIN and begin is not None:
            inside = [t for t in loops if begin <= t <= tick]
            edges = [max((t for t in loops if t <= begin), default=begin)] + inside + [min((t for t in loops if t >= tick), default=tick)]
            windows.append(dict(ticks=tick - begin, dispatcher_loops=len(inside), longest_gap=max(b - a for a, b in zip(edges, edges[1:]))))
            begin = None
    gaps = [b - a for a, b in zip(loops, loops[1:])]
    return dict(windows=windows, loops=len(loops), longest_gap_anywhere=max(gaps, default=None))


def measure():
    table, out = tasks(), {}
    for name in jobs():
        path = RUNS / f'm86-stk-{name}/run.json'
        if not path.exists():
            continue
        r = json.loads(path.read_text())
        row = dict(failure=r.get('failure'), photos=len(r.get('photos') or []), code_bytes=r.get('code_bytes'))
        try:
            memory = bytes.fromhex((r.get('peek') or {})[hex(STACKS[0])])
            row['stacks'] = {tid: I.stack_used(memory, STACKS[0], tid, t['base'], t['size']) for tid, t in table.items()}
            margins = sorted((t['size'] - row['stacks'][tid], tid) for tid, t in table.items())
            row['lowest_margins'] = margins[:4]
            row['task27'] = row['stacks'][27]
        except (KeyError, I.Unmeasured) as error:
            row['stacks_unmeasured'] = repr(error)
        if name != 'ready-stock':
            try:
                row['balance'] = I.balance(r)
            except I.Unmeasured as error:
                row['balance_unmeasured'] = str(error)
        if name.startswith('ready'):
            try:
                row['ready'] = ready_wait(name)
            except I.Unmeasured as error:
                row['ready_unmeasured'] = str(error)
        out[name] = row
    (PROV / 'stack/measure.json').write_bytes(json.dumps(dict(tasks={k: dict(v, base=hex(v['base'])) for k, v in table.items()}, runs=out), indent=1).encode() + b'\n')
    for name, row in out.items():
        print(name, json.dumps({k: v for k, v in row.items() if k != 'stacks'}))


if __name__ == '__main__':
    if sys.argv[1] == 'run':
        names, workers = sys.argv[2:], 2
        if '--workers' in names:
            i = names.index('--workers')
            workers = int(names[i + 1])
            names = names[:i]
        with ThreadPoolExecutor(workers) as pool:
            for name, code in pool.map(run, names):
                print(name, code, flush=True)
    else:
        measure()
