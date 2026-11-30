# SPDX-License-Identifier: GPL-2.0-or-later
"""M33 Gate 5: stock-only recheck after the hide-films fix. Watches the whole candidate [0x4D0000,0x600000) and the bank,
reported separately for the first page [0x4D0000,0x4D1000) and the last page [0x5FF000,0x600000), through boot, a
language change and its restore (the checked M32 route). Region rules and route constants come from
reports/m32_tools/scenarios_full.py (unchanged). The fix is emulator-mod code, so a stock-only session cannot run it:
this confirms the stock memory picture is unchanged. Emulator only. No camera."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
from m32_tools import scenarios_full as F
from x100t_dev import two_boot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold
from x100t_dev.power_cycle import start_board
from x100t_dev.rec_sweep import leave_menu
from x100t_dev.still_effects import to_row

FIRST_PAGE, LAST_PAGE = (0x4D0000, 0x4D1000), (0x5FF000, 0x600000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board, native = rec.board, rec.board._native
    native.memory_watch_begin(F.WATCH, limit=F.WATCH_LIMIT)
    report = dict(watch=[[hex(a), hex(b)] for a, b in F.WATCH], stages=[], failure=None)

    def drain(name, extra=None):
        state = native.memory_watch_state()
        writes, pages = defaultdict(Counter), Counter()
        for r in state['records']:
            if r['source'].endswith('read'):
                continue
            lo, hi = r['physical'], r['physical'] + r['size']
            writes[F.region(lo, hi)]['%s %s' % (r['source'], hex(lo & ~0xFFF))] += r['size']
            for name_, (a, b) in (('first page', FIRST_PAGE), ('last page', LAST_PAGE)):
                if lo < b and hi > a:
                    pages[name_] += r['size']
        native.memory_watch_end()
        native.memory_watch_begin(F.WATCH, limit=F.WATCH_LIMIT)
        row = dict(stage=name, violation=state['violation'], records=len(state['records']),
                   writes={k: dict(v) for k, v in writes.items()}, edge_pages=dict(pages),
                   language_word=bytes(board.inspect_memory(F.LANGUAGE_WORD, 4)).hex())
        row.update(extra or {})
        report['stages'].append(row)
        print(name, {k: sum(v.values()) for k, v in writes.items()}, dict(pages), flush=True)

    def change(direction):
        before = bytes(board.inspect_memory(F.LANGUAGE_WORD, 4)).hex()
        rec.open_menu()
        rec.tap('LEFT', 0.8)
        to_row(rec, F.SETUP_TAB_ROW)
        rec.tap('RIGHT', 0.8)
        to_row(rec, F.LANGUAGE_ROW)
        rec.tap('EXE_M', 1.5)
        rec.tap(direction, 0.8)
        rec.tap('EXE_M', 3)
        hold(board, 2)
        try:
            leave_menu(rec)
        except RuntimeError:
            rec.tap('DISP_B', 1)
        return dict(language_before=before, language_after=bytes(board.inspect_memory(F.LANGUAGE_WORD, 4)).hex())

    try:
        board.run(150_000_000)
        drain('boot')
        drain('language change', change('DOWN'))
        drain('language restore', change('UP'))
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    report['candidate_write_bytes'] = sum(sum(s['writes'].get('CANDIDATE', {}).values()) for s in report['stages'])
    (args.output / 'recheck.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: report[k] for k in ('failure', 'candidate_write_bytes')}))


if __name__ == '__main__':
    main()
