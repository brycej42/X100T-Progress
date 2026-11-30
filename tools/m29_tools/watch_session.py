# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gates 4-5: one stock-only emulator session with the native RAM write watch and function watch.

Stock firmware only (no adapter, no harness install). From the first instruction:
  * memory_watch over RETAINED [0x4D0000,0x600000) and EXCLUDED [0x600000,0x640000): every write with its source
    (cpu or model-bus, i.e. a device/DMA write) and size;
  * function_watch on the callees that failed the M28 structural callee-save audit, with return sites at every call
    site + 4: registers at entry and at return. A callee whose return state differs from its entry state in r4-r11 or
    sp is a counterexample to callee-saved preservation (AAPCS) on that path.
Stages: boot, photo, playback, menus. Observations cover the paths this session took, never all paths, so no site is
promoted on this evidence. Writes OUT/watch.json. Emulator only; no camera."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from x100t_dev import two_boot
from x100t_dev.film_capture import shoot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold, modes
from x100t_dev.power_cycle import start_board
from m29_tools.regions import EXCLUDED, RETAINED

CALLEE_SAVED = list(range(4, 12)) + [13]


def failing_callees():
    h = json.loads(Path('reports/m28-prov/held_sites.json').read_text())
    return sorted(int(c, 16) for c, v in h['callees'].items() if not v['ok'])


def call_sites(targets):
    from m25_tools.exec_units import load_units
    sites = []
    for u in load_units():
        n = len(u.data) // 4
        words = memoryview(u.data)[:n * 4].cast('I')
        for k in range(n):
            w = words[k]
            if (w >> 24) & 0xF != 0xB:
                continue
            a = u.address + 4 * k
            off = w & 0xFFFFFF
            t = (a + 8 + (off - (1 << 24) if off & 0x800000 else off) * 4) & 0xFFFFFFFF
            if t in targets:
                sites.append(a)
    return sites


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--no-functions', action='store_true', help='memory watch only')
    parser.add_argument('--no-memory', action='store_true', help='function watch only')
    parser.add_argument('--svc-only', action='store_true', help='watch only the callees that failed on svc')
    parser.add_argument('--boot-only', action='store_true', help='stop after boot')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    targets = failing_callees()
    if args.svc_only:
        h = json.loads(Path('reports/m28-prov/held_sites.json').read_text())
        targets = sorted(int(c, 16) for c, v in h['callees'].items() if not v['ok'] and 'svc' in v['reason'])
    returns = sorted({s + 4 for s in call_sites(set(targets))})
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    if not args.no_memory:
        board._native.memory_watch_begin([RETAINED, EXCLUDED], limit=2_000_000)
    if not args.no_functions:
        board._native.function_watch_begin(targets, quota=16, edge_limit=4096, state_limit=20000, return_sites=returns,
                                           quota_per_edge=True)
    report = dict(watched_callees=[hex(t) for t in targets], return_sites=len(returns), stages=[], failure=None)
    try:
        board.run(150_000_000)
        report['stages'].append(dict(stage='boot', modes=modes(board)))
        if args.boot_only:
            raise StopIteration('boot only')
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)
        report['stages'].append(dict(stage='photo', modes=modes(board)))
        rec.tap('K_PLAY', 4)
        for key in 'RIGHT LEFT DISP_B DISP_B'.split():
            rec.tap(key, 1.5)
        rec.tap('K_PLAY', 3)
        report['stages'].append(dict(stage='playback', modes=modes(board)))
        rec.open_menu()
        for key in ['DOWN'] * 7 + ['LEFT'] + ['DOWN'] * 7 + ['RIGHT', 'EXE_M']:
            rec.tap(key, 0.8)
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        report['stages'].append(dict(stage='menus', modes=modes(board)))
    except StopIteration:
        pass
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    mem = board._native.memory_watch_state() if not args.no_memory else dict(violation=None, records=[])
    func = board._native.function_watch_state() if not args.no_functions else dict(states=[], dropped_states=0, dropped_edges=0)
    writes = defaultdict(Counter)
    for r in mem['records']:
        if r['source'].endswith('read'):
            continue
        region = 'retained' if RETAINED[0] <= r['physical'] < RETAINED[1] else 'excluded'
        writes[region]['%s %s' % (r['source'], hex(r['physical']))] += r['size']
    report['memory'] = dict(violation=mem['violation'], records=len(mem['records']),
                            write_bytes={k: dict(v) for k, v in writes.items()},
                            retained_writes=sum(writes['retained'].values()), excluded_writes=sum(writes['excluded'].values()))
    observed, violations, returned = Counter(), [], 0
    for s in func['states']:
        observed[s['callee']] += 1
        if s.get('returned') is None:
            continue
        returned += 1
        changed = [k for k in CALLEE_SAVED if s['registers'][k] != s['returned'][k]]
        if changed:
            violations.append(dict(callee=hex(s['callee']), lr=hex(s['registers'][14]), registers=['r%d' % k if k < 13 else 'sp' for k in changed],
                                   entry=[hex(s['registers'][k]) for k in changed], exit=[hex(s['returned'][k]) for k in changed]))
    report['functions'] = dict(states=len(func['states']), returned_states=returned, dropped_states=func['dropped_states'],
                               dropped_edges=func['dropped_edges'], callees_observed=len(observed),
                               callees_returned=len({s['callee'] for s in func['states'] if s.get('returned') is not None}),
                               preservation_violations=violations)
    (args.output / 'watch.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: report[k] for k in ('failure', 'memory', 'functions')}, default=str)[:2000])


if __name__ == '__main__':
    main()
