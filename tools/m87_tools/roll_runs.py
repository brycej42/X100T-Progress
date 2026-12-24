# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 sections 8 and 14 (X100T_M87_FILM_ROLL.md, X100T_M87_ENDURANCE.md, X100T_M87_TASK_STACK.md): FILM ROLL shot as a roll, and long
continuous sessions, on the approved runner with every M87 option in the image. AUTO POWER OFF keeps its
2 MIN. The emulators stop answering in playback at its fifth or sixth visit in one power-on, stock without the mod too (playstock,
uptime-stock, mix24stock; m87-play-stock12 on build 12; B-31), so mix100 visits playback four times and then opens the menu instead.
AUTO POWER OFF was suspected first and cleared (uptime-stock-apo, mix100-pass4).

  count     36 frames: single, RAW+JPEG, FILM SIMULATION, ISO, WHITE BALANCE, AE and DYNAMIC RANGE BKT, one press each, the FILM
            ROLL page shown after each (expected frames used: 1, 2, 3, 4, 5, 8, 11)
  custom    CUSTOM SETTINGS BKT on a roll, one press (1), then CANCEL ROLL and a single shot
  review    IMAGE DISP. CONTINUOUS: a photo on a roll, then FINISH ROLL and another, the screen 2 s after each
  cut       two photos of 36, stock power-off          resume   the same card and NAND: the page, a photo, the page
  roll12, roll24, roll36   a whole roll (every effect on), the page every sixth photo, then one photo more
  two36     two 36-frame rolls in one session (72 photos)
  mix100    100 NORMAL photos (one card's worth in the emulator's memory) with, in turn, MENU, playback, Q and a film change between them, no roll
  mix24stock  the same first 24 cycles in stock firmware (--control)
  features  one power-on of the proposed default image, 30 presses: every film with every effect (20), C1 and C2 recalled, a recipe, 65:24 ULTRAFINE,
            4:3 FINE+RAW, FILM SIMULATION BKT, CUSTOM SETTINGS BKT, a photo after playback, MENU and Q, AE BKT, then C7 (saved clean at the start)
  featuresref  a camera that did none of it: C7 saved and recalled, one photo; features' last photo must equal it

    python reports/m87_tools/roll_runs.py run NAME [NAME ...] [--workers N]     python reports/m87_tools/roll_runs.py measure"""
import json
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m87_tools import instruments as I  # noqa: E402
from m87_tools.bracket_runs import CARD, FLAGS, FRESH, LIVE, OPTIONS, RAW, THREE, drive, page  # noqa: E402
from m87_tools.probe import launch  # noqa: E402
from x100t_dev.custom_run import OK, choose, save, select, tab, text  # noqa: E402

RUNS = DEV / 'reports/custom-run'
QUAL = DEV.parents[2] / 'm59-experimental/m60/qual80'
STACKS, OPTIONS_AT = (0xD65300, 0xDB3B00), 0x5F2CC0
FINE, L32 = 'OPEN LEFT ROW0 RIGHT FILMROW UP UP EXE_M EXE_M EXIT', 'OPEN LEFT ROW0 RIGHT FILMROW UP UP UP EXE_M EXE_M EXIT'
NORMAL = 'OPEN LEFT ROW0 RIGHT FILMROW UP UP EXE_M DOWN EXE_M EXIT'
CYCLE, FILMS = ('OPEN WAIT1 EXIT WAIT1', 'K_PLAY WAIT3 K_PLAY WAIT2', 'K_Q WAIT1 K_Q WAIT1', 'FILM'), (3, 1)


def roll(*pairs, show=False):
    """The FILM ROLL page: (row, list row) choices. Row 0 START, FINISH, CANCEL; 1 length 36, 24, 12; 2 recipe; 3 lock; 4 review; 5 counter."""
    keys = tab(5, 47) + [OK]
    for row, value in pairs:
        keys += choose(row, value)
    return text(keys + (['WAIT1', 'SHOW:page-@'] if show else []) + ['DISP_B', 'EXIT']) + ' WAIT1'


IDLE = 'OPEN WAIT1 EXIT WAIT50 '
UP = ['K_PLAY WAIT14 SHOW:play-@ K_PLAY WAIT14 SHOW:live-@'] * 9     # in playback for half of the time around it
SHOWN = roll(show=True)
START, FINISH, CANCEL = (0, 0), (0, 1), (0, 2)
SETUP2 = 'OPEN LEFT ROW5 DOWN DOWN RIGHT'
# presses, not ROW: right after RIGHT the cursor read is still the tab's
AWAKE = f'{SETUP2} {"DOWN " * 5}SHOW EXE_M SHOW EXE_M SHOW ROW2 EXE_M SHOW DISP_B DISP_B EXIT WAIT1'       # AUTO POWER OFF: OFF (5 MIN, 2 MIN, OFF)
SCREEN, LEAVE, WATCH = f'{SETUP2} DOWN DOWN EXE_M', 'DISP_B DISP_B EXIT WAIT1', 'CALLS:8a9bb8,10810bc'       # SCREEN SET-UP, on IMAGE DISP.
down = lambda n: 'DRIVE WAIT1 ' + 'DOWN ' * n + 'EXE_M WAIT1'
FINEONLY = 'OPEN LEFT ROW0 RIGHT FILMROW UP UP EXE_M UP UP EXE_M EXIT WAIT1'


def effects():
    """Every effect: the tail of M83's recorded every-effect drive (a sealed run, read only), as M86's stack runs."""
    recorded = json.loads((RUNS / 'm83-probe-stkb-arm/run.json').read_text())['arguments']['drive']
    head, tail = 'OPEN FILMROW UP UP EXE_M EXE_M EXIT OPEN FILMROW UP UP UP EXE_M EXE_M EXIT ', ' WATCH:d7d9c8:d7e3a8'
    assert recorded.startswith(head) and recorded.endswith(tail)
    # its card had no recipes; with this card's, CREATIVE EFFECTS is row 42, not 38 (the first mix100, two36 and roll36 runs, kept as -pass2)
    return recorded[len(head):-len(tail)].replace('ROW38 ', 'ROW42 ')


def whole(length, row):
    between = [SHOWN if (i + 1) % 6 == 0 else 'WAIT1' for i in range(length)]
    return f'{FINE} {L32} {effects()} {roll((1, row), START, show=True)}', between, 30


def mixed(n):
    return [CYCLE[0 if i % 4 == 1 and i > 16 and n == 100 else i % 4] + (f'{FILMS[i // 4 % 2]} WAIT1' if i % 4 == 3 else '') for i in range(n - 1)]


EVERY_FILM = (0, 1, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23)        # film_surfaces.FILMS
QUALITY = lambda moves: f'OPEN LEFT ROW0 RIGHT FILMROW UP UP EXE_M {moves} EXE_M EXIT WAIT1'           # FINE, NORMAL, FINE+RAW, NORMAL+RAW, RAW, ULTRAFINE
SIZE = lambda moves: f'OPEN LEFT ROW0 RIGHT FILMROW UP UP UP EXE_M {moves} EXE_M EXIT WAIT1'           # L 3:2, 16:9, 1:1, 65:24, 4:3, ...
CLEAN = text(save(7)) + ' WAIT2'


def features():
    """(keys before a press, files it saves): the mixed session's presses after the first."""
    recall = lambda slot: text(select(slot)) + ' WAIT2'
    return [(f'FILM{f} WAIT1', 1) for f in EVERY_FILM[1:]] + [
        (recall(1), 1), (recall(2), 1), ('OPEN LEFT ROW5 RIGHT ROW36 EXE_M ROW1 EXE_M EXIT WAIT1', 1),
        (f'{QUALITY("DOWN " * 5)} {SIZE("DOWN " * 3)}', 1), (f'{QUALITY("UP " * 3)} {SIZE("DOWN")}', 1),
        (f'{QUALITY("UP UP")} {SIZE("UP " * 4)} {down(4)}', 3), (page(1, 1, 2, 3), 3),
        (f'{page(0)} K_PLAY WAIT3 K_PLAY WAIT2 OPEN WAIT1 EXIT WAIT1 K_Q WAIT1 K_Q WAIT1', 1), (down(2), 3),
        (f'DRIVE WAIT1 UP UP EXE_M WAIT1 {recall(7)}', 1)]


def jobs():
    B7 = FRESH[:2]
    twice = whole(36, 0)
    return {
        'count': (FRESH, f'{drive(0)} {roll(START, show=True)}',
                  [f'{SHOWN} {RAW}', f'{SHOWN} {FINEONLY} {down(4)}', f'{SHOWN} DRIVE WAIT1 UP EXE_M WAIT1', f'{SHOWN} {down(2)}',
                   f'{SHOWN} DRIVE WAIT1 UP UP UP EXE_M WAIT1', f'{SHOWN} {down(4)}', SHOWN], 60),      # each ends with the live view and its counter
        'custom': (FRESH, f'{THREE} {LIVE} {drive(0)} {roll((2, 3), START, show=True)} {page(1, 1, 2, 3)}',
                   [f'{SHOWN} {page(0)} {roll(CANCEL, show=True)}', SHOWN], 60),
        'review': (FRESH, f'{SCREEN} EXE_M ROW0 EXE_M SHOW {LEAVE} {WATCH} {roll(START)} CALLS_STOP {SCREEN} SHOW {LEAVE} BURST0.2 WAIT2 SHOW WAIT5 '
                          f'{WATCH} {roll(FINISH)} CALLS_STOP {SCREEN} SHOW {LEAVE} BURST0.2 WAIT2 SHOW', None, 20),
        'apoprobe': (B7 + ['--control'], AWAKE, None, 5), 'awakeprobe': (B7 + FRESH[2:], AWAKE, None, 5),
        'reviewprobe': (FRESH, f'{SETUP2} DOWN DOWN SHOW EXE_M SHOW DOWN DOWN DOWN DOWN SHOW EXE_M SHOW', None, 5),
        'cut': (FRESH + ['--save-media', '--halt'], f'{THREE} {LIVE} {roll((2, 1), START, show=True)}', ['WAIT1', SHOWN], 40),
        'resume': (['--media', 'reports/custom-run/m87-roll-cut'], SHOWN, [SHOWN], 40),
        'roll12': (B7 + FRESH[2:], *whole(12, 2)), 'roll24': (B7 + FRESH[2:], *whole(24, 1)), 'roll36': (B7 + FRESH[2:], *whole(36, 0)),
        'two36': (B7 + FRESH[2:], twice[0], twice[1][:35] + [roll(START, show=True)] + twice[1][:35], 30),
        'mix100': (B7 + FRESH[2:], f'{NORMAL} {L32} {effects()}', mixed(100), 30),
        # mix100 again up to where it stopped, with pictures; the same steps, so the same camera state
        'mix23': (B7 + FRESH[2:], f'{NORMAL} {L32} {effects()}', [k if i < 20 else k.replace('WAIT', f'SHOW:s{i}-@ WAIT', 1) + f' SHOW:e{i}-@'
                                                                 for i, k in enumerate(mixed(100)[:23])], 30),
        # photo and playback 15 to 25 minutes after power-on: where mix100 stopped (kept as -pass3)
        'uptime-stock': (B7 + ['--control'], IDLE * 16, UP, 30),
        'uptime-stock-apo': (B7 + ['--control'], f'{AWAKE} ' + IDLE * 16, UP, 30),
        'uptime': (B7, IDLE * 16, UP, 30),
        # stock alone: playback opened and left again and again, with short and long stays
        'playstock': (B7 + ['--control'], FINE, [' '.join(f'K_PLAY WAIT3 SHOW:p{i:02} K_PLAY WAIT2 SHOW:q{i:02}' for i in range(1, 11))], 10),
        'playstock1': (B7 + ['--control'], FINE, [' '.join(f'K_PLAY WAIT1 SHOW:p{i:02} K_PLAY WAIT1 SHOW:q{i:02}' for i in range(1, 11))], 10),
        'features': (B7 + FRESH[2:], f'{FINE} {L32} {CLEAN} {THREE} {effects()}', [keys for keys, _ in features()], 20),
        'featuresref': (B7 + FRESH[2:], f'{FINE} {L32} {CLEAN} {text(select(7))} WAIT2', [], 20),
        'mix24stock': (B7 + ['--control'], f'{FINE} {L32}', mixed(24), 30),
    }


def run(name):
    flags, before, between, after = jobs()[name]
    (PROV / 'roll').mkdir(parents=True, exist_ok=True)
    peek = PROV / 'roll/peek.json'
    if not peek.exists():
        peek.write_bytes(json.dumps([[hex(STACKS[0]), hex(STACKS[1] - STACKS[0])], [hex(OPTIONS_AT), '0x40']]).encode() + b'\n')
    # every picture of the page gets its own name: page-00 in the first keys, then page-NN after photo NN
    before = before.replace('@', '00')
    if name == 'count':
        between = [keys + ' WAIT1 SHOW:live-@' for keys in between]
    between = between and [keys.replace('@', f'{i:02d}') + (' HEAP' if i % 10 == 0 else '') for i, keys in enumerate(between, 1)]
    shots = 0 if between is None else len(between) + (0 if name in ('count', 'custom', 'cut', 'resume') else 1)
    base = [f if f != '400000' else '2097152' for f in FLAGS]
    return name, launch('m87-roll-' + name, base + flags + ['--shots', str(shots), '--after', str(after), '--drive', f'WAIT1 {before}',
                                                            '--between', '|'.join(between or ['WAIT1']), '--peek', str(peek)],
                        {} if name.startswith(('mix', 'uptime', 'play', 'features')) else OPTIONS)      # mix: the proposed default image itself


def tasks():
    """The kernel's creation records (M84's run m84-stk-tasks2): id -> entry, priority, size, base."""
    info = bytes.fromhex(json.loads((QUAL / 'm84-stk-tasks2/report.json').read_text())['peeks'][0]['bytes'])
    out = {}
    for i in range(len(info) // 0x28):
        w = struct.unpack_from('<10I', info, i * 0x28)
        if w[4] >= 0x100 and STACKS[0] <= w[5] < STACKS[1]:
            out[w[8]] = dict(entry=hex(w[2]), priority=w[3] + 1, size=w[4], base=w[5])
    return out


def measure():
    table, out = tasks(), {}
    for name in jobs():
        path = RUNS / f'm87-roll-{name}/run.json'
        if not path.exists():
            continue
        r = json.loads(path.read_text())
        row = dict(failure=r.get('failure'), shots=len(r.get('shots') or []), photos=len(r.get('photos') or []), rafs=len(r.get('rafs') or []),
                   code_bytes=r.get('code_bytes'))
        peek = {int(k, 0): bytes.fromhex(v) for k, v in (r.get('peek') or {}).items()}
        if OPTIONS_AT in peek:
            row['options'] = list(struct.unpack('<16I', peek[OPTIONS_AT]))
        try:
            row['stacks'] = {tid: I.stack_used(peek[STACKS[0]], STACKS[0], tid, t['base'], t['size']) for tid, t in table.items()}
            row['lowest_margins'] = sorted((t['size'] - row['stacks'][tid], tid) for tid, t in table.items())[:4]
            row['task27'] = row['stacks'][27]
        except (KeyError, I.Unmeasured) as error:
            row['stacks_unmeasured'] = repr(error)
        if name != 'mix24stock':
            try:
                row['balance'] = I.balance(r)
            except I.Unmeasured as error:
                row['balance_unmeasured'] = str(error)
        passes = [(p['end_ticks'] - p['start_ticks']) / 12e6 for p in r.get('passes') or [] if 'end_ticks' in p and 'start_ticks' in p]
        if passes:
            row['pass_seconds'] = dict(n=len(passes), first=round(passes[0], 3), last=round(passes[-1], 3), min=round(min(passes), 3),
                                       max=round(max(passes), 3))
        row['heap'] = [h['top_span'] for h in r.get('heap') or []]
        # camera time from one photo to the next (its keys, the photo, the wait after it): the first and last ten of a long session
        ticks = [s['modes']['ticks'] for s in r.get('shots') or [] if s.get('modes')]
        cycle = [(b - a) / 12e6 for a, b in zip(ticks, ticks[1:])]
        if len(cycle) >= 24:
            row['cycle_seconds'] = dict(first_ten=round(sum(cycle[:10]) / 10, 2), last_ten=round(sum(cycle[-10:]) / 10, 2), longest=round(max(cycle), 2))
        out[name] = row
    (PROV / 'roll/measure.json').write_bytes(json.dumps(dict(tasks={k: dict(v, base=hex(v['base'])) for k, v in table.items()}, runs=out),
                                                        indent=1).encode() + b'\n')
    base = (out.get('roll12') or {}).get('stacks')
    for name, row in out.items():
        print(name, json.dumps({k: v for k, v in row.items() if k != 'stacks'}))
        if base and row.get('stacks'):
            print('   deeper than roll12:', {t: v - base[t] for t, v in row['stacks'].items() if v > base[t]})


if __name__ == '__main__':
    if sys.argv[1] == 'run':
        names, workers = sys.argv[2:], 2
        if '--workers' in names:
            i = names.index('--workers')
            workers, names = int(names[i + 1]), names[:i]
        with ThreadPoolExecutor(workers) as pool:
            for name, code in pool.map(run, names):
                print(name, code, flush=True)
    else:
        measure()
