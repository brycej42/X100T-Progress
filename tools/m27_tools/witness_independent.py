# SPDX-License-Identifier: GPL-2.0-or-later
"""M27: independent witness check for the 1,028 PENDING_WITNESS sites (M26 Gate 6).

Shares no proof logic with reports/m26_tools/transfer_v2.py, paired_recount.cfg_blocks_v2 or the M18/M19 Analyzer.
It proves an access's footprint from a straight-line window that ends at the site, evaluated from ALL REGISTERS UNKNOWN:

  window start  walk back from the site; stop BEFORE
                  * any address in the entry set E (below), so no control can join inside the window;
                  * the instruction after an unconditional transfer that cannot fall through (only reachable by jump);
                  * an undecodable word; 64 instructions.
  entry set E   every direct branch/call target (raw B/BL/BLX encodings) in every executable unit; every aligned word
                anywhere in the executable units whose value lies in an executable unit (literal pools, jump tables,
                function-pointer tables: a superset); every movw/movt pair value in an executable unit; every target of
                `mov lr,pc`, `add/sub rX,pc,#k`. Residual assumption, stated: code addresses are only formed by these
                means (no arithmetic on a code address before an indirect jump).
  evaluation    exact 32-bit values for movw, movt, mov/mvn #imm, register copies, add/sub/orr/eor/and/bic/lsl with
                known operands, and ldr rX,[pc,#k] reading a word of the SAME unit (assumption: a loaded unit does not
                modify its own literal pool). Every other register write, every conditional write and every writeback
                makes the register unknown. A call (bl/blx) makes every register unknown in STRICT mode; in AAPCS mode
                r4-r11 and sp survive (reported separately; AAPCS results are not promoted).
  footprint     computed twice: from Capstone's operand semantics and from the encoding decoder (oracle v2); they must
                agree exactly, or the site stays UNVERIFIED. The oracle is v3: v2 laid general-register LDM/STM out as
                increment-after whatever P/U say, which this cross-check exposed.
Classes: VERIFIED_NO_OVERLAP, VERIFIED_OVERLAP (a hazard), UNVERIFIED:<reason>. Offline. No camera."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
import capstone
from capstone import arm as A
import interval_domain as D
from m27_tools import oracle_v3 as V      # v2 + block direction (the defect this checker exposed)

C0, C1 = 0x004D0000, 0x00640000
MAX_WINDOW = 64
STATUS = {getattr(A, n) for n in ('ARM_REG_CPSR', 'ARM_REG_APSR', 'ARM_REG_APSR_NZCV', 'ARM_REG_SPSR', 'ARM_REG_FPSCR',
                                  'ARM_REG_FPSCR_NZCV') if hasattr(A, n)}
REGNUM = {getattr(A, 'ARM_REG_R%d' % k): k for k in range(13)}
REGNUM.update({A.ARM_REG_SP: 13, A.ARM_REG_LR: 14, A.ARM_REG_PC: 15})
AAPCS_KEPT = {4, 5, 6, 7, 8, 9, 10, 11, 13}


def ror(v, r):
    return ((v >> r) | (v << (32 - r))) & 0xFFFFFFFF if r else v


class Units:
    """Executable units as (name, address, bytes); lookups by address."""

    def __init__(self, units):
        self.units = [tuple(u) for u in sorted(units, key=lambda u: u[1])]
        self.md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
        self.md.detail = True
        self._ins = {}

    def unit_of(self, a):
        for u in self.units:                                  # the stored tuple itself, so identity comparisons hold
            if u[1] <= a < u[1] + len(u[2]):
                return u
        return None

    def word(self, a):
        u = self.unit_of(a)
        if u is None or a + 4 > u[1] + len(u[2]):
            return None
        return int.from_bytes(u[2][a - u[1]:a - u[1] + 4], 'little')

    def ins(self, a):
        if a not in self._ins:
            w = self.word(a)
            self._ins[a] = None if w is None else next(self.md.disasm(w.to_bytes(4, 'little'), a), None)
        return self._ins[a]

    def in_code(self, v):
        return v % 4 == 0 and self.unit_of(v) is not None


def entry_set(units):
    """E: see the module docstring. Raw-encoding scan (no Capstone), every executable unit."""
    E = set()
    for name, base, data in units.units:
        n = len(data) // 4
        words = memoryview(data)[:n * 4].cast('I')
        prev_movw = {}
        for k in range(n):
            w = words[k]
            a = base + 4 * k
            if units.in_code(w):
                E.add(w)
            op = (w >> 25) & 7
            cond = w >> 28
            if op == 0b101:                                   # B / BL / BLX(imm)
                off = w & 0xFFFFFF
                off = (off - (1 << 24) if off & 0x800000 else off) * 4
                t = (a + 8 + off + (((w >> 24) & 1) * 2 if cond == 0xF else 0)) & 0xFFFFFFFF
                E.add(t)
            if w & 0x0FF00000 == 0x03000000:                  # MOVW
                prev_movw[(w >> 12) & 0xF] = ((w >> 4) & 0xF000) | (w & 0xFFF)
            elif w & 0x0FF00000 == 0x03400000:                # MOVT
                rd = (w >> 12) & 0xF
                if rd in prev_movw:
                    v = ((((w >> 4) & 0xF000) | (w & 0xFFF)) << 16) | prev_movw.pop(rd)
                    if units.in_code(v):
                        E.add(v)
            if w & 0x0FFFFFFF == 0x01A0E00F:                  # mov lr, pc
                E.add(a + 8)
            if w & 0x0FEF0000 == 0x028F0000 or w & 0x0FEF0000 == 0x024F0000:   # add/sub rX, pc, #imm
                imm = ror(w & 0xFF, 2 * ((w >> 8) & 0xF))
                v = (a + 8 + imm) if ((w >> 21) & 0xF) == 0b0100 else (a + 8 - imm)
                E.add(v & 0xFFFFFFFF)
    return E


def _no_fallthrough(i):
    """Unconditional transfer after which the next word is reachable only by a jump."""
    if i.cc not in (A.ARM_CC_AL, A.ARM_CC_INVALID):
        return False
    mn = i.mnemonic
    if mn == 'b' or mn.startswith('bx'):
        return True
    try:
        _, writes = i.regs_access()
    except Exception:
        return True
    return A.ARM_REG_PC in writes and not mn.startswith(('bl', 'blx'))


def window(units, E, site):
    start = site
    for _ in range(MAX_WINDOW):
        if start in E:
            break
        prev = start - 4
        u = units.unit_of(prev)
        if u is None or u is not units.unit_of(site):
            break
        i = units.ins(prev)
        if i is None or _no_fallthrough(i):
            break
        start = prev
    return start


def _imm_op(i, k):
    return i.operands[k].imm & 0xFFFFFFFF if len(i.operands) > k and i.operands[k].type == A.ARM_OP_IMM else None


def _reg_op(i, k):
    return REGNUM.get(i.operands[k].reg) if len(i.operands) > k and i.operands[k].type == A.ARM_OP_REG else None


def step(units, i, regs, mode, site_unit):
    """Forward transfer for one instruction; regs maps register number -> exact value (absent = unknown)."""
    mn, ops = i.mnemonic, i.operands
    try:
        _, writes = i.regs_access()
    except Exception:
        regs.clear()
        return
    writes = {REGNUM[w] for w in writes if w in REGNUM}
    # Calls, and (M28 fix) supervisor calls and breakpoints: the handler's register preservation is the same kind of
    # assumption as AAPCS, so STRICT keeps nothing across them.
    if (mn.startswith(('bl', 'blx')) and not mn.startswith(('bls', 'blt', 'ble', 'blo'))) or mn.startswith(('svc', 'swi', 'bkpt')):
        keep = AAPCS_KEPT if mode == 'aapcs' else set()
        for r in list(regs):
            if r not in keep:
                del regs[r]
        return
    cond = i.cc not in (A.ARM_CC_AL, A.ARM_CC_INVALID)
    new = None
    rd = _reg_op(i, 0)
    shifted = any(o.shift.type != 0 for o in ops if o.type == A.ARM_OP_REG)
    mn = mn[:-1] if mn.endswith('s') and mn[:-1] in ('mov', 'mvn', 'add', 'sub', 'orr', 'eor', 'and', 'bic', 'lsl') else mn
    if not cond and rd is not None and rd != 15:
        def val(k):
            r = _reg_op(i, k)
            if r == 15:
                return (i.address + 8) & 0xFFFFFFFF
            return regs.get(r) if r is not None else _imm_op(i, k)
        if mn == 'movw' and len(ops) == 2:
            new = _imm_op(i, 1)
        elif mn == 'movt' and len(ops) == 2:
            old = regs.get(rd)
            new = None if old is None else ((old & 0xFFFF) | (_imm_op(i, 1) << 16)) & 0xFFFFFFFF
        elif mn in ('mov', 'mvn') and len(ops) == 2 and not shifted:
            v = val(1)
            new = None if v is None else (v if mn == 'mov' else ~v & 0xFFFFFFFF)
        elif mn in ('add', 'sub', 'orr', 'eor', 'and', 'bic') and len(ops) == 3 and not shifted:
            a, b = val(1), val(2)
            if a is not None and b is not None:
                new = {'add': a + b, 'sub': a - b, 'orr': a | b, 'eor': a ^ b, 'and': a & b, 'bic': a & ~b}[mn] & 0xFFFFFFFF
        elif mn == 'lsl' and len(ops) == 3 and _imm_op(i, 2) is not None:
            a = val(1)
            new = None if a is None else (a << _imm_op(i, 2)) & 0xFFFFFFFF
        elif mn == 'ldr' and len(ops) == 2 and ops[1].type == A.ARM_OP_MEM and ops[1].mem.base == A.ARM_REG_PC \
                and not ops[1].mem.index and not getattr(i, 'writeback', False):
            at = i.address + 8 + ops[1].mem.disp
            if units.unit_of(at) is site_unit:
                new = units.word(at)
    for w in writes:
        regs.pop(w, None)
    if new is not None and rd in writes:
        regs[rd] = new


def _width(mn):
    if mn.startswith(('ldrd', 'strd', 'ldrexd', 'strexd')):
        return 8
    if mn.startswith(('ldrb', 'strb', 'ldrsb', 'ldrexb', 'strexb', 'swpb')):
        return 1
    if mn.startswith(('ldrh', 'strh', 'ldrsh', 'ldrexh', 'strexh')):
        return 2
    return 4


def footprint_capstone(i, regs):
    """(lo, hi) byte range touched by the site, from Capstone operands and the known registers; None if unknown."""
    mn, ops = i.mnemonic, i.operands
    mem = [o for o in ops if o.type == A.ARM_OP_MEM]
    regops = [o for o in ops if o.type == A.ARM_OP_REG]

    def known(r):
        return regs.get(REGNUM.get(r))
    if mn.startswith(('push', 'pop', 'ldm', 'stm', 'vpush', 'vpop', 'vldm', 'vstm')):
        if mn.startswith(('push', 'pop', 'vpush', 'vpop')):
            base, lst = known(A.ARM_REG_SP), regops
        else:
            base, lst = known(regops[0].reg), regops[1:]
        if base is None:
            return None
        size = 8 if any(i.reg_name(o.reg).startswith('d') for o in lst) else 4
        n = len(lst) * size
        suffix = mn.rstrip('.').split('.')[0]
        if mn.startswith(('push', 'vpush')) or suffix.endswith('db'):
            lo = base - n
        elif suffix.endswith('da'):
            lo = base - n + 4
        elif suffix.endswith('ib'):
            lo = base + 4
        else:
            lo = base
        return lo, lo + n
    if not mem:
        return None
    m = mem[0].mem
    base = (i.address + 8) if m.base == A.ARM_REG_PC else known(m.base)
    if base is None:
        return None
    after = [o for k, o in enumerate(ops) if k > ops.index(mem[0])]
    post = bool(after) or (getattr(i, 'writeback', False) and getattr(i, 'post_index', False))
    if mn.startswith(('vldr', 'vstr')):
        width = 8 if i.reg_name(ops[0].reg).startswith('d') else 4
    elif mn.startswith(('ldr', 'str', 'swp')):
        width = _width(mn)
    else:
        return None
    if post:
        addr = base
    else:
        addr = base + m.disp
        if m.index:
            idx = known(m.index)
            if idx is None:
                return None
            idx = (idx << m.lshift) if m.lshift else idx
            addr = addr - idx if getattr(mem[0], 'subtracted', False) else addr + idx
    return addr, addr + width


def footprint_oracle(word, addr, regs):
    status, effs, _ = V.decode(word, addr)
    if status != 'memory' or not effs:
        effs = V.block_pc_effects(word, addr) if ((word >> 25) & 7) == 0b100 and ((word >> 16) & 0xF) == 15 else []
        if not effs:
            return None
    dregs = {k: D.exact(v) for k, v in regs.items()}
    key = {k: k for k in range(16)}
    lo = hi = None
    for e in effs:
        if e.unknown_footprint:
            return None
        _, val = V.evaluate(e, dregs, key)
        if val[0] != 'exact':
            return None
        a = val[1]
        lo = a if lo is None else min(lo, a)
        hi = a + e.width if hi is None else max(hi, a + e.width)
    return lo, hi


def check(units, E, site, mode='strict'):
    i = units.ins(site)
    if i is None:
        return 'UNVERIFIED:undecodable', None
    start = window(units, E, site)
    site_unit = units.unit_of(site)
    regs = {}
    a = start
    while a < site:
        step(units, units.ins(a), regs, mode, site_unit)
        a += 4
    fc = footprint_capstone(i, regs)
    if fc is None:
        return 'UNVERIFIED:base_unknown', dict(start=start)
    fo = footprint_oracle(units.word(site), site, regs)
    if fo is None:
        return 'UNVERIFIED:oracle_unknown', dict(start=start, capstone=fc)
    if (fc[0] & 0xFFFFFFFF, fc[1] - fc[0]) != (fo[0] & 0xFFFFFFFF, fo[1] - fo[0]):
        return 'UNVERIFIED:decoders_disagree', dict(start=start, capstone=fc, oracle=fo)
    lo, hi = fc
    if lo < 0 or hi > 1 << 32:
        return 'UNVERIFIED:wraps', dict(start=start, footprint=fc)
    cls = 'VERIFIED_NO_OVERLAP' if hi <= C0 or lo >= C1 else 'VERIFIED_OVERLAP'
    return cls, dict(start=start, window=(site - start) // 4, lo=lo, hi=hi)


def run(out=Path('reports/m27-prov/witness_independent.json')):
    """Check every PENDING_WITNESS site in both modes. Promotion rule: only STRICT VERIFIED_NO_OVERLAP sites may leave
    PENDING_WITNESS; AAPCS-only results are corroboration, not promotion. Refuses to overwrite."""
    from collections import Counter
    from m25_tools.exec_units import load_units
    if out.exists():
        raise SystemExit('refusing to overwrite %s' % out)
    units = Units([(u.name, u.address, u.data) for u in load_units()])
    E = entry_set(units)
    pend = json.loads(Path('reports/m26-prov/unk_to_no_pending_witness.json').read_text())['populations']
    rec = dict(schema='m27-witness-independent-1', candidate=[C0, C1], entry_set_size=len(E), max_window=MAX_WINDOW,
               rule=__doc__.split('\n\n')[0], populations={})
    for pop, p in pend.items():
        rows, counts = [], {}
        for mode in ('strict', 'aapcs'):
            counts[mode] = Counter()
        for a in p['pending_addrs']:
            row = dict(addr=a)
            for mode in ('strict', 'aapcs'):
                cls, info = check(units, E, int(a, 16), mode)
                row[mode] = cls
                if info and 'lo' in info:
                    row[mode + '_footprint'] = [hex(info['lo']), hex(info['hi'])]
                counts[mode][cls] += 1
            rows.append(row)
        promoted = [r['addr'] for r in rows if r['strict'] == 'VERIFIED_NO_OVERLAP']
        rec['populations'][pop] = dict(sites=len(rows), counts={m: dict(c) for m, c in counts.items()},
                                       promoted=promoted, hazards=[r for r in rows if 'VERIFIED_OVERLAP' in (r['strict'], r['aapcs'])],
                                       rows=rows)
        print(pop, {m: dict(c) for m, c in counts.items()}, 'promoted', len(promoted))
    out.write_text(json.dumps(rec, indent=1))


if __name__ == '__main__':
    run()
