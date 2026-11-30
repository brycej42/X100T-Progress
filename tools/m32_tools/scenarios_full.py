# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 Gates 1 and 4: stock-only scenario sessions (no mod image anywhere in RAM) with a native RAM write watch over the
whole candidate [0x4D0000,0x600000), one page beyond each edge, and the excluded language bank [0x600000,0x640000) as the
positive control (its loads arrive as device writes, `model-bus-write`).

Every record is classified by the bytes it touches: CANDIDATE (any byte inside), BANK, EDGE_BELOW, EDGE_ABOVE. A write that
straddles 0x4D0000 or 0x600000 counts as CANDIDATE. The watch is drained after every stage. Inputs are native keys only;
the menu cursor is read (inspection), never written. Rows come from the checked menu facts of x100t-111 (setup node
0xaa1f7c: LANGUAGE is row 2, WIRELESS SETTINGS row 15; setup tab = root row 8).

Sessions (--session):
  main   boot, menu walk, photo, extended playback, bracket, photo, language change and back, wireless settings page,
         WLAN key (if the transport accepts it), card eject (last: it drops the modeled supply)
  movie  boot, DRIVE -> movie, S2 twice (the emulator refused this in M30; recorded, never overridden)
  patched-language   POSITIVE CONTROL, not stock behavior: an explicit harness RAM patch sets every row of the language
         table (0xaecfb8, stride 12) to destination 0x5E0000, 2 blocks ([0x5E0000,0x620000), straddling 0x600000),
         then changes the language. The watch must report CANDIDATE device writes; the patch is recorded in the report.
A stage the emulator refuses is recorded with its error and the session stops. Emulator only. No camera."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow
from x100t_dev import two_boot
from x100t_dev.film_capture import shoot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold, modes
from x100t_dev.power_cycle import start_board
from x100t_dev.rec_sweep import leave_menu
from x100t_dev.still_effects import to_row, cursor

CANDIDATE = (0x4D0000, 0x600000)
BANK = (0x600000, 0x640000)
WATCH = [(CANDIDATE[0] - 0x1000, BANK[1] + 0x1000)]
LANGUAGE_WORD = 0xc69d0c
LANGUAGE_TABLE, PATCH_DESTINATION = 0xaecfb8, 0x5E0000
SETUP_TAB_ROW, LANGUAGE_ROW, WIRELESS_ROW = 8, 2, 15
WATCH_LIMIT = 4_000_000
MMIO_LIMIT = 8_000_000


def region(lo, hi):
    """Region of a write covering [lo, hi)."""
    if lo < CANDIDATE[1] and hi > CANDIDATE[0]:
        return 'CANDIDATE'
    if lo < BANK[1] and hi > BANK[0]:
        return 'BANK'
    return 'EDGE_BELOW' if hi <= CANDIDATE[0] else 'EDGE_ABOVE'


def in_candidate_value(v):
    p = v & ~(1 << 30)
    return CANDIDATE[0] <= p < CANDIDATE[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--session', choices=('main', 'movie', 'patched-language'), required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    native = board._native
    report = dict(session=args.session, candidate=[hex(v) for v in CANDIDATE], bank=[hex(v) for v in BANK],
                  watch=[[hex(a), hex(b)] for a, b in WATCH], stages=[], refused=None, not_exercised=[])
    mmio = defaultdict(Counter)
    native.memory_watch_begin(WATCH, limit=WATCH_LIMIT)

    def language():
        return board.inspect_memory(LANGUAGE_WORD, 4)

    def drain(name, extra=None):
        state = native.memory_watch_state()
        by_region = defaultdict(Counter)
        candidate_records, edge_records = [], []
        for r in state['records']:
            if r['source'].endswith('read'):
                continue
            lo = r['physical']
            reg = region(lo, lo + r['size'])
            by_region[reg]['%s %s' % (r['source'], hex(lo & ~0xFFF))] += r['size']
            if reg in ('EDGE_BELOW', 'EDGE_ABOVE') and len(edge_records) < 50:
                edge_records.append(dict(region=reg, source=r['source'], physical=hex(lo), size=r['size'],
                                         pc=hex(r['pc']) if r['pc'] is not None else None))
            if reg == 'CANDIDATE' and len(candidate_records) < 200:
                candidate_records.append(dict(source=r['source'], physical=hex(lo), size=r['size'],
                                              pc=hex(r['pc']) if r['pc'] is not None else None))
        native.memory_watch_end()
        native.memory_watch_begin(WATCH, limit=WATCH_LIMIT)
        row = dict(stage=name, modes=modes(board), violation=state['violation'], records=len(state['records']),
                   writes={k: dict(v) for k, v in sorted(by_region.items())}, candidate_records=candidate_records,
                   edge_records=edge_records,
                   language_word=bytes(language()).hex())
        row.update(extra or {})
        report['stages'].append(row)
        print(name, {k: sum(v.values()) for k, v in by_region.items()}, state['violation'], flush=True)

    def stage(name, action):
        board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=MMIO_LIMIT)
        failure, extra = None, None
        try:
            extra = action()
        except Exception as error:
            failure = f'{type(error).__name__}: {str(error)[:300]}'
        try:
            for row in board.end_mmio_watch():
                if row.operation.value == 'write' and in_candidate_value(row.value):
                    mmio[(hex(row.address), hex(row.value))][hex(row.pc)] += 1
        except Exception as error:
            report.setdefault('mmio_errors', []).append(f'{name}: {type(error).__name__}: {str(error)[:200]}')
        try:
            drain(name, extra)
        except Exception as error:
            report.setdefault('drain_errors', []).append(f'{name}: {type(error).__name__}: {str(error)[:200]}')
        if failure:
            report['refused'] = dict(stage=name, error=failure)
            return False
        return True

    def setup_row(row):
        rec.open_menu()
        for key in ('LEFT',):
            rec.tap(key, 0.8)
        to_row(rec, SETUP_TAB_ROW)
        rec.tap('RIGHT', 0.8)
        to_row(rec, row)

    def menu_walk():
        rec.open_menu()
        rows = []
        for _ in range(40):
            rows.append(cursor(rec))
            rec.tap('DOWN', 0.5)
        leave_menu(rec)
        return dict(cursor_rows=rows)

    def photo():
        rec.open_menu()
        leave_menu(rec)
        hold(board, 2)
        shoot(rec)

    def playback():
        rec.tap('K_PLAY', 4)
        for key in ['RIGHT', 'LEFT'] * 4 + ['DISP_B', 'DISP_B', 'DISP_B']:
            rec.tap(key, 1.5)
        rec.tap('K_PLAY', 3)

    def bracket():
        for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
            rec.tap(key, 0.8)
        shoot(rec)
        hold(board, 20)
        for key in 'DRIVE UP UP UP UP EXE_M'.split():
            rec.tap(key, 0.8)

    def change_language(direction):
        before = bytes(language()).hex()
        setup_row(LANGUAGE_ROW)
        rec.tap('EXE_M', 1.5)
        rec.tap(direction, 0.8)
        rec.tap('EXE_M', 3)
        hold(board, 2)
        try:
            leave_menu(rec)
        except RuntimeError:
            rec.tap('DISP_B', 1)
        return dict(language_before=before, language_after=bytes(language()).hex())

    def wireless_page():
        setup_row(WIRELESS_ROW)
        rec.tap('EXE_M', 2)
        rec.capture('wireless-settings')
        rec.tap('DISP_B', 1)
        leave_menu(rec)

    def wlan_key():
        try:
            rec.tap('WLAN', 3)
        except ValueError as error:
            report['not_exercised'].append(f'WLAN key: the physical transport refuses it ({error})')
            return dict(wlan='not accepted by the transport')
        rec.capture('after-wlan')
        rec.tap('DISP_B', 1)
        return dict(wlan='pressed')

    def eject():
        card = CardFiles.for_board(board)
        native.card_contacts(card.name, False, False)
        hold(board, 3)

    def movie():
        for key in ['DRIVE'] + ['DOWN'] * 8 + ['EXE_M']:
            rec.tap(key, 0.8)
        report['movie_modes'] = modes(board)
        rec.tap('S2', 1)
        hold(board, 4)
        rec.tap('S2', 1)
        hold(board, 4)

    board.run(150_000_000)
    drain('boot')
    if args.session == 'main':
        plan = (('menu walk', menu_walk), ('photo', photo), ('extended playback', playback), ('film bracket', bracket),
                ('photo after bracket', photo), ('language change', lambda: change_language('DOWN')),
                ('language restore', lambda: change_language('UP')), ('wireless settings page', wireless_page),
                ('WLAN key', wlan_key), ('card eject', eject))
    elif args.session == 'movie':
        plan = (('movie', movie),)
    else:
        patch = []
        for i in range(35):
            row = LANGUAGE_TABLE + 12 * i
            patch.append(dict(row=i, words_before=[hex(int.from_bytes(bytes(board.inspect_memory(row + 4 * k, 4)), 'little')) for k in range(3)]))
            board.write_memory(row + 4, (2).to_bytes(4, 'little'))
            board.write_memory(row + 8, PATCH_DESTINATION.to_bytes(4, 'little'))
        report['harness_patch'] = dict(kind='RAM patch (positive control)', table=hex(LANGUAGE_TABLE), destination=hex(PATCH_DESTINATION),
                                       blocks=2, rows=patch)
        plan = (('patched language change', lambda: change_language('DOWN')),)
    ok = True
    for name, action in plan:
        if ok:
            ok = stage(name, action)
    done = {s['stage'] for s in report['stages']}
    report['not_exercised'] += [name for name, _ in plan if name not in done]
    report['candidate_valued_mmio_writes'] = [dict(register=a, value=v, writers=dict(w)) for (a, v), w in sorted(mmio.items())]
    report['candidate_write_bytes'] = sum(sum(s['writes'].get('CANDIDATE', {}).values()) for s in report['stages'])
    report['bank_write_bytes'] = sum(sum(s['writes'].get('BANK', {}).values()) for s in report['stages'])
    (args.output / 'scenarios.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: report[k] for k in ('refused', 'candidate_write_bytes', 'bank_write_bytes')}))


if __name__ == '__main__':
    main()
