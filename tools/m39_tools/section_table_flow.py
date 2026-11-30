# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 Gate 5: forward flow from the section-table accessors, one call level deep. New relative to M37, which looked
backward from each store over a straight-line window and could not follow a table pointer into a callee.

From every `bl` to an accessor:
- 0x920958 (getter: the pointer-word address -> 'P'), 0x920974 (entry lookup -> 'T'), 0x9209dc (header word 1, the
  F05 structure inside the unit -> 'T'); 0x9209c8 returns header word 2's value, not a pointer, and is not followed;
the result register r0 is marked and followed forward through the caller (mov and immediate add/sub/orr carry a mark;
a load through 'P' yields 'T'; any other write clears it) until a return, an unconditional branch or 64 instructions.
Recorded: every store whose base register is marked (a write into the protected unit unless the offset leaves it), and
every call that receives a marked register in r0-r3 (an escape). Each escape's callee is then scanned from its entry
the same way with those argument registers marked, up to its first return or 96 instructions; calls inside it end the
scan for registers r0-r3 (a further level is not followed and is counted as unfollowed).

This is a straight-line, one-level method: branches are not explored, so a missing store is not proof. Results are
reported as found/unfollowed counts, never as a bound. Offline. No camera.

Usage: python reports/m39_tools/section_table_flow.py OUTPUT.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'm17_tools'), str(HERE.parents[1] / 'src')]
from capstone import arm as A  # noqa: E402
from m27_tools import witness_independent as W  # noqa: E402

ACCESSORS = {0x920958: 'P', 0x920974: 'T', 0x9209dc: 'T'}
CALLER_LIMIT, CALLEE_LIMIT = 64, 96
STORE = ('str', 'stm', 'push', 'vstr', 'vstm', 'vpush', 'swp', 'strex')
REG = {getattr(A, 'ARM_REG_R%d' % k): k for k in range(13)}
REG.update({A.ARM_REG_SB: 9, A.ARM_REG_SL: 10, A.ARM_REG_FP: 11, A.ARM_REG_IP: 12})


def target(i):
    imm = [o for o in i.operands if o.type == A.ARM_OP_IMM]
    return imm[0].imm if i.mnemonic in ('bl', 'blx') and imm else None


def follow(units, start, marks, limit):
    """Walk forward from `start` with register marks. Returns (stores, escapes, end_reason)."""
    stores, escapes = [], []
    a = start
    for _ in range(limit):
        i = units.ins(a)
        if i is None:
            return stores, escapes, 'undecodable'
        mn, ops = i.mnemonic, i.operands
        regs = [REG.get(o.reg) for o in ops if o.type == A.ARM_OP_REG]
        mem = [o for o in ops if o.type == A.ARM_OP_MEM]
        if mn.startswith(STORE) and mem:
            base = REG.get(mem[0].mem.base)
            if base in marks:
                stores.append(dict(site=hex(a), ins='%s %s' % (mn, i.op_str), mark=marks[base], disp=mem[0].mem.disp))
        if mn in ('bl', 'blx'):
            args = {r: m for r, m in marks.items() if r is not None and r <= 3}
            if args:
                escapes.append(dict(site=hex(a), callee=hex(target(i)) if target(i) is not None else 'indirect', args=args))
            marks = {r: m for r, m in marks.items() if r is not None and r >= 4}       # AAPCS: r0-r3 clobbered
        elif mn.startswith('ldr') and mem and regs:
            base = REG.get(mem[0].mem.base)
            through = base is not None and marks.get(base) == 'P'
            marks.pop(regs[0], None)
            if through:
                marks[regs[0]] = 'T'
        elif mn in ('mov', 'add', 'sub', 'orr') and regs:
            src = regs[1] if len(regs) > 1 else None
            if src in marks and len(regs) == 2:
                marks[regs[0]] = marks[src]
            else:
                marks.pop(regs[0], None)
        elif regs and not mn.startswith(('str', 'cmp', 'cmn', 'tst', 'teq', 'b', 'push', 'stm', 'vstr', 'vstm')):
            marks.pop(regs[0], None)
        if (mn == 'bx' and i.op_str == 'lr') or (mn.startswith('pop') and 'pc' in i.op_str) or (mn.startswith('ldm') and 'pc' in i.op_str):
            return stores, escapes, 'return'
        if mn == 'b':
            return stores, escapes, 'branch'
        if not marks:
            return stores, escapes, 'no marks'
        a += 4
    return stores, escapes, 'limit'


def accessor_calls(units):
    out = []
    for name, base, data in units.units:
        for off in range(0, len(data) - 3, 4):
            w = int.from_bytes(data[off:off + 4], 'little')
            if (w >> 24) & 0xf == 0xb and (w >> 25) & 7 == 5:
                imm = w & 0xffffff
                if imm & 0x800000:
                    imm -= 1 << 24
                t = base + off + 8 + imm * 4
                if t in ACCESSORS:
                    out.append((base + off, t))
    return out


def analyze(units):
    calls = accessor_calls(units)
    rows, callees = [], {}
    for site, accessor in calls:
        stores, escapes, end = follow(units, site + 4, {0: ACCESSORS[accessor]}, CALLER_LIMIT)
        rows.append(dict(site=hex(site), accessor=hex(accessor), stores=stores, escapes=escapes, end=end))
        for e in escapes:
            key = (e['callee'], tuple(sorted(e['args'].items())))
            callees.setdefault(key, []).append(e['site'])
    scanned = []
    for (callee, args), sites in sorted(callees.items()):
        if callee == 'indirect':
            scanned.append(dict(callee=callee, args=dict(args), from_sites=sites, followed=False))
            continue
        stores, escapes, end = follow(units, int(callee, 16), dict(args), CALLEE_LIMIT)
        scanned.append(dict(callee=callee, args=dict(args), from_sites=sites, followed=True, stores=stores,
                            further_escapes=escapes, end=end))
    return dict(accessor_calls=len(calls), callers=rows, callees=scanned,
                caller_stores=sum(len(r['stores']) for r in rows),
                escapes=sum(len(r['escapes']) for r in rows),
                callee_stores=sum(len(c.get('stores', [])) for c in scanned),
                unfollowed=sum(1 for c in scanned if not c['followed']) + sum(len(c.get('further_escapes', [])) for c in scanned))


def main():
    from m25_tools.exec_units import load_units
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    out = analyze(units)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if not isinstance(v, list)})


if __name__ == '__main__':
    main()
