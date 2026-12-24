# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 14 (X100T_M87_TASK_STACK.md, X100T_M87_SCHEDULING.md; copied from M86's stack_runs.py): the approved runner, the proposed
default image (-Oz, bracket, names, warning), every effect on. Long runs read the same stacks in roll_runs.py.

  ready        one photo; the interface dispatcher's loop and the mod's pass bounds recorded in order with virtual ticks
  ready-stock  the same photo on stock firmware (--control)
  bkt          CUSTOM SETTINGS BKT over C1 C2 C3, the live settings holding every effect, three photos from one press

The features only experimental build 12 can run (m60/qual80/m87-stk-NAME, the same stacks read from its memory):
  line-dark, line-bright   the image with every option: LINE at 65:24 with FILM ROLL's counter, both displays, half-press, a photo, playback, on a
                           nearly black and on a nearly white scene (the line must be seen on both)
  line-off, line-stock     the same steps with FRAMING STYLE OFF and no roll, and on stock firmware
  phone    the proposed default: a 65:24 photo sent as a reduced copy, then a photo      movie  the proposed default: a movie started and stopped

The interrupt stack (0xFFFF0000-0xFFFFA000) can be read only in the experimental runner: m60/qual80/m87-irq-G, M86's m86-irq-G steps
(boot, a RAW CONVERSION, a photo) on this milestone's default image; `measure` reads its report.

    python reports/m87_tools/stack_runs.py run NAME [NAME ...] [--workers N]     (reports/custom-run/m87-stk-NAME)
    python reports/m87_tools/stack_runs.py write12                             (the build 12 jobs; list m59-experimental/m87/stk.txt)
    python reports/m87_tools/stack_runs.py measure                             (reports/m87-prov/stack/measure.json)"""
import json
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m87_tools import instruments as I  # noqa: E402
from m87_tools.bracket_runs import FLAGS, FRESH, LIVE, THREE, page  # noqa: E402
from m87_tools.probe import launch  # noqa: E402

RUNS = DEV / 'reports/custom-run'
QUAL = DEV.parents[2] / 'm59-experimental/m60/qual80'
MEDIA = ['--media', 'reports/custom-run/build7']
STACKS = (0xD65300, 0xDB3B00)
FINE, RAW = 'OPEN FILMROW UP UP EXE_M EXE_M EXIT', 'OPEN FILMROW UP UP EXE_M DOWN DOWN EXE_M EXIT'
L32 = 'OPEN FILMROW UP UP UP EXE_M EXE_M EXIT'
IRQ = (0xFFFF0000, 0xA000)         # kernel0's interrupt stack ends at 0xFFFFA000 (M86, irq_stack.py)
LOOP, BEGIN, START = 0xf88434, 0x1cb57a4, 0x1cb52f4
POINTS = f'CALLS:{LOOP:x},{BEGIN:x},{START:x}'


def effects():
    """Every effect: the tail of M83's recorded every-effect drive (a sealed run, read only)."""
    drive = json.loads((RUNS / 'm83-probe-stkb-arm/run.json').read_text())['arguments']['drive']
    head, tail = f'{FINE} {L32} ', ' WATCH:d7d9c8:d7e3a8'
    assert drive.startswith(head) and drive.endswith(tail)
    return drive[len(head):-len(tail)]


def jobs():
    every = effects()
    with_recipes = every.replace('ROW38 ', 'ROW42 ')          # CREATIVE EFFECTS, four rows lower once a card holds recipes
    return {'bkt': (f'{THREE} {LIVE} {with_recipes} {page(1, 1, 2, 3)}', FRESH + ['--after', '60'], {}),
            'ready': (f'{FINE} {L32} {every} {POINTS}', MEDIA + ['--after', '20', '--between', 'CALLS_STOP'], dict(SCAN='1', SEQ='1')),
            'ready-stock': (f'{FINE} {L32} {POINTS}', MEDIA + ['--after', '20', '--between', 'CALLS_STOP', '--control'], dict(SCAN='1', SEQ='1'))}


def run(name):
    drive, extra, env = jobs()[name]
    (PROV / 'stack').mkdir(parents=True, exist_ok=True)
    peek = PROV / 'stack/peek-stacks.json'
    if not peek.exists():
        peek.write_bytes(json.dumps([[hex(STACKS[0]), hex(STACKS[1] - STACKS[0])]]).encode() + b'\n')
    return name, launch('m87-stk-' + name, FLAGS + ['--drive', f'WAIT1 {drive}', '--peek', str(peek)] + extra, env)


def jobs12():
    from m87_tools import framing_runs as F, phone_runs as P
    from m87_tools.conv_runs import STACKS as READ
    phone = P.jobs()['final-l6524']
    line = dict(plan='m87-prov/plan-m87-all-oz', steps=F.STEPS[:-1] + [READ, 'SAVE'], fx=F.settings(1, 1, True))
    return {'line-dark': dict(line, scene=0.06), 'line-bright': dict(line, scene=-0.06),
            'line-off': dict(line, scene=0.06, fx=F.settings(3, 1, False)), 'line-stock': dict(line, scene=0.06, stage='A'),
            'phone': dict(plan=phone['plan'], photo=phone['photos'][0], steps=[*P.OPEN, *P.JOIN(), *P.SENT(), *P.AFTER[:-1], READ, 'SAVE']),
            'movie': dict(plan='m87-prov/plan-m87-photo-oz', steps=['R:100', 'P:fn1_button', 'R:50', 'R:50', 'R:50', READ, 'P:fn1_button', 'R:200', READ, 'SAVE'])}


def write12():
    from PIL import Image
    from m87_tools.phone_runs import HERE, SCENES
    chart, names = Image.open(SCENES / 'framing-chart.bmp').convert('RGB'), []
    for short, j in jobs12().items():
        name = 'm87-stk-' + short
        if (QUAL / name).exists():
            print('kept', name)
            continue
        share = j.get('scene', 1)               # the chart at 6% of its brightness, or 6% below white
        scene = SCENES / f'scene-{name}.bmp'
        chart.point(lambda v: round(v * share) if share > 0 else round(255 + (255 - v) * share)).save(scene)
        args = [f'--sensor-scene {scene.as_posix()}']
        if 'fx' in j:
            fx = PROV / 'stack' / f'{name}-FXSETS.BIN'
            fx.write_bytes(j['fx'])
            args.append(f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()}')
        if 'photo' in j:
            args = [f'--card-file DCIM/100_FUJI/DSCF0001.JPG={j["photo"].as_posix()}', f'--phone {(HERE / "phone.json").as_posix()}',
                    f'--access-point {(HERE / "access-point.json").as_posix()}']
        files = dict(stage=j.get('stage', 'G'), plan=j['plan'], apo='OFF', build='12', limit='3600 900', steps=' '.join(j['steps']), args=' '.join(args))
        for kind, value in files.items():
            (QUAL / f'{name}-{kind}.txt').write_bytes(f'{value}\n'.encode())
        names.append(name)
    (DEV.parents[2] / 'm59-experimental/m87/stk.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m87/stk.txt')


def measure12(table):
    out = {}
    for short in jobs12():
        path = QUAL / f'm87-stk-{short}/report.json'
        if not path.exists():
            continue
        r = json.loads(path.read_text())
        memory = [bytes.fromhex(p['bytes']) for p in r['peeks'] if int(p['address'], 0) == STACKS[0]][-1]
        stacks = {tid: I.stack_used(memory, STACKS[0], tid, t['base'], t['size']) for tid, t in table.items()}
        out[short] = dict(error=r.get('error'), lowest_margins=sorted((t['size'] - stacks[tid], tid) for tid, t in table.items())[:4],
                          task27=stacks[27], stacks=stacks)
    return out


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
    path = RUNS / f'm87-stk-{name}/call-sequence.json'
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
        path = RUNS / f'm87-stk-{name}/run.json'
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
    report = QUAL / 'm87-irq-G/report.json'
    irq = []
    if report.exists():
        peeks = [p for p in json.loads(report.read_text())['peeks'] if int(p['address'], 0) == IRQ[0]]
        irq = [dict(step=p['step'], used=I.zero_fill_used(bytes.fromhex(p['bytes']), 0, IRQ[1])) for p in peeks]
    print('interrupt stack', irq)
    (PROV / 'stack/measure.json').write_bytes(json.dumps(dict(tasks={k: dict(v, base=hex(v['base'])) for k, v in table.items()}, runs=out, build12=(late := measure12(table)), interrupt=irq), indent=1).encode() + b'\n')
    for name, row in {**out, **late}.items():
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
        {'write12': write12, 'measure': measure}[sys.argv[1]]()
