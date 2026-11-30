# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 Gate 2: which stores could modify the firmware section table in RAM: the whole static unit `section_table`
[0x8A0000,0x8A0400) (header words read by 0x920958/0x9209c8/0x9209dc, the entries [0x8A0040,0x8A016C) read by 0x920974,
the structure at 0x8A01A4 read by F05), with the pointer word 0x8A0000 reported separately, and their 0x40000000 aliases.

Two methods, kept separate:
  1. Strict footprint (M27 witness checker logic, unchanged: straight-line window to the site, all registers unknown at
     the window start, constants only; a call makes everything unknown). It can prove a constant-address store in or out
     of the table. It cannot bound a store through a loaded or computed pointer.
  2. Table-pointer provenance, inside the same window: a register is TABLE_DERIVED when it holds the return value of
     the pointer getter 0x920958 (returns the constant 0x8A0000) or of the entry lookup 0x920974 (returns an entry), a
     word loaded through the constant 0x8A0000, or a constant inside the table; mov/add/sub/orr with an immediate keep
     the mark; any other write clears it. A store whose base is TABLE_DERIVED could reach the table (a syntactic alias,
     not a demonstrated write).
Every store site in the executable units is classified:
  KNOWN_IN_TABLE      strict footprint touches [0x8A0004,0x8A0400) or its alias (hazard)
  KNOWN_POINTER_WORD  strict footprint touches 0x8A0000-0x8A0003
  KNOWN_OUTSIDE       strict footprint misses both
  STACK_RELATIVE      base is sp (or push/vpush); stack, not the table, unless sp itself pointed there
  TABLE_DERIVED       base carries the provenance mark (method 2)
  UNKNOWN_BASE        none of the above: not bounded by either method
Offline. Static only; no execution. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'm17_tools')]
from capstone import arm as A
from m27_tools import witness_independent as W

OUT = Path('reports/m37-prov/section_table_stores.json')
POINTER = (0x8A0000, 0x8A0004)
ENTRIES = (0x8A0004, 0x8A0400)            # the rest of the unit: header words, entries, structures
GETTER, LOOKUP = 0x920958, 0x920974
STORE = ('str', 'stm', 'push', 'vstr', 'vstm', 'vpush', 'swp', 'strex')
REG = {getattr(A, 'ARM_REG_R%d' % k): k for k in range(13)}
REG.update({A.ARM_REG_SP: 13, A.ARM_REG_LR: 14, A.ARM_REG_PC: 15})


def phys(a):
    return a & ~(1 << 30) & 0xFFFFFFFF


def touches(lo, hi, rng):
    return phys(lo) < rng[1] and phys(hi - 1) >= rng[0] if hi > lo else False


def is_store(i):
    return i is not None and i.mnemonic.startswith(STORE)


def base_reg(i):
    mn = i.mnemonic
    if mn.startswith(('push', 'vpush')):
        return 13
    mem = [o for o in i.operands if o.type == A.ARM_OP_MEM]
    if mem:
        return REG.get(mem[0].mem.base)
    regs = [o for o in i.operands if o.type == A.ARM_OP_REG]
    return REG.get(regs[0].reg) if regs else None


def provenance(units, E, site, getter=GETTER, lookup=LOOKUP):
    """Marks at `site` (method 2), within the strict window: 'P' = holds the pointer-word address (getter result or the
    constant 0x8A0000), 'T' = points into the table (lookup result, a word loaded through a 'P' register, or a constant
    inside the entries). mov and immediate add/sub/orr carry a mark; any other write clears it."""
    start = W.window(units, E, site)
    marks, consts = {}, {}
    a = start
    while a < site:
        i = units.ins(a)
        W.step(units, i, consts, 'strict', units.unit_of(site))
        mn, ops = i.mnemonic, i.operands
        regs = [REG.get(o.reg) for o in ops if o.type == A.ARM_OP_REG]
        mem = [o for o in ops if o.type == A.ARM_OP_MEM]
        imm = [o for o in ops if o.type == A.ARM_OP_IMM]
        if mn in ('bl', 'blx'):
            tgt = imm[0].imm if imm else None
            marks = {0: 'P'} if tgt == getter else {0: 'T'} if tgt == lookup else {}
        elif mn.startswith('ldr') and mem and regs:
            b = REG.get(mem[0].mem.base)
            through_pointer = b is not None and marks.get(b) == 'P'     # a header word (any offset); read before the write
            marks.pop(regs[0], None)
            if through_pointer:
                marks[regs[0]] = 'T'
        elif mn in ('mov', 'add', 'sub', 'orr') and regs:
            src = regs[1] if len(regs) > 1 else None
            if src is not None and src in marks and (len(regs) == 2):
                marks[regs[0]] = marks[src]
            else:
                marks.pop(regs[0], None)
        elif regs and not mn.startswith(('str', 'cmp', 'cmn', 'tst', 'teq', 'b', 'push', 'stm', 'vstr', 'vstm')):
            marks.pop(regs[0], None)
        for r, v in consts.items():
            if v is None:
                continue
            if phys(v) in range(*POINTER):
                marks[r] = 'P'
            elif phys(v) in range(*ENTRIES):
                marks[r] = 'T'
        a += 4
    return marks, consts


def classify(units, E, site, getter=GETTER, lookup=LOOKUP):
    i = units.ins(site)
    cls, info = W.check(units, E, site, mode='strict')
    fp = info and (info.get('lo'), info.get('hi'))
    if cls.startswith('VERIFIED') and fp[0] is not None:
        lo, hi = fp
        if touches(lo, hi, ENTRIES):
            return 'KNOWN_IN_TABLE', dict(lo=hex(lo), hi=hex(hi))
        if touches(lo, hi, POINTER):
            return 'KNOWN_POINTER_WORD', dict(lo=hex(lo), hi=hex(hi))
        return 'KNOWN_OUTSIDE', None
    b = base_reg(i)
    if b == 13:
        return 'STACK_RELATIVE', None
    marks, _ = provenance(units, E, site, getter, lookup)
    if b in marks:
        return 'TABLE_DERIVED', dict(base='r%d' % b, mark=marks[b], op='%s %s' % (i.mnemonic, i.op_str))
    return 'UNKNOWN_BASE', dict(reason=cls)


def sites(units):
    for name, base, data in units.units:
        for k in range(len(data) // 4):
            a = base + 4 * k
            try:
                i = units.ins(a)
            except Exception:
                continue
            if is_store(i):
                yield a


def run():
    from m25_tools.exec_units import load_units
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    counts, special, n = Counter(), [], 0
    for s in sites(units):
        cls, info = classify(units, E, s)
        counts[cls] += 1
        n += 1
        if cls in ('KNOWN_IN_TABLE', 'KNOWN_POINTER_WORD', 'TABLE_DERIVED'):
            special.append(dict(site=hex(s), unit=units.unit_of(s), cls=cls, info=info,
                                ins='%s %s' % (units.ins(s).mnemonic, units.ins(s).op_str)))
        if n % 50000 == 0:
            print(n, dict(counts), flush=True)
    OUT.write_text(json.dumps(dict(schema='m37-section-table-stores-1', store_sites=n, counts=dict(counts),
                                   pointer=[hex(v) for v in POINTER], entries=[hex(v) for v in ENTRIES],
                                   getter=hex(GETTER), lookup=hex(LOOKUP), special=special), indent=1))
    print(n, dict(counts), len(special))


if __name__ == '__main__':
    run()


# ---- method 3 (added after a false negative): relaxed lookback ----
# The strict window collapses where most addresses are in the entry set (in `boot`, at address 0, small data words look
# like code addresses), so method 2 never saw boot's real store into the unit at 0x1fa0 (str r3, [r2, #4] with
# r2 = [0x8A000C]). Method 3 walks back at most RELAXED instructions, ignoring entry-set boundaries but stopping after an
# unconditional transfer, and applies the same marks. A hit is POSSIBLE_TABLE_ALIAS: a syntactic possibility (control may
# join inside the lookback), never a demonstrated write.
RELAXED = 16


def relaxed_start(units, site):
    a = site
    for _ in range(RELAXED):
        prev = a - 4
        try:
            i = units.ins(prev)
        except Exception:
            break
        if i is None or W._no_fallthrough(i) or units.unit_of(prev) != units.unit_of(site):
            break
        a = prev
    return a


def relaxed_marks(units, site, getter=GETTER, lookup=LOOKUP):
    """Method 2's marks over the relaxed lookback (constants via the same strict stepper)."""
    class Window:
        pass
    start = relaxed_start(units, site)
    saved = W.window
    W.window = lambda u, E, s: start          # reuse provenance() with the relaxed start
    try:
        return provenance(units, set(), site, getter, lookup)[0]
    finally:
        W.window = saved


def run_relaxed(out=Path('reports/m37-prov/section_table_stores_relaxed.json')):
    """Method 3 over every store the strict pass left UNKNOWN_BASE, plus window-collapse coverage per unit."""
    from m25_tools.exec_units import load_units
    if out.exists():
        raise SystemExit('refusing to overwrite %s' % out)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    unit_name = lambda a: units.unit_of(a)[0] if isinstance(units.unit_of(a), tuple) else units.unit_of(a)
    collapse, total, possible, n = Counter(), Counter(), [], 0
    for s in sites(units):
        cls, _ = classify(units, E, s)
        name = unit_name(s)
        total[name] += 1
        if W.window(units, E, s) == s:
            collapse[name] += 1
        if cls != 'UNKNOWN_BASE':
            continue
        i = units.ins(s)
        b = base_reg(i)
        marks = relaxed_marks(units, s)
        if b in marks:
            possible.append(dict(site=hex(s), unit=name, mark=marks[b], ins='%s %s' % (i.mnemonic, i.op_str),
                                 lookback_start=hex(relaxed_start(units, s))))
        n += 1
        if n % 100000 == 0:
            print(n, len(possible), flush=True)
    out.write_text(json.dumps(dict(schema='m37-section-table-relaxed-1', relaxed_lookback=RELAXED,
                                   window_collapse={k: dict(sites=total[k], zero_length_window=collapse[k]) for k in total},
                                   unknown_base_examined=n, possible_table_alias=possible), indent=1))
    print(n, len(possible), {k: (collapse[k], total[k]) for k in total})
