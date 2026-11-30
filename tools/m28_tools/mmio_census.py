# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 Gate 2: which MMIO pages does X100T 1.11 code touch, and does any constant candidate address reach an MMIO register?

One forward sweep per executable unit with the M27 straight-line evaluator (witness_independent.step, STRICT mode):
registers reset at every entry-set address and after every non-fall-through transfer, so constants are followed through
movw/movt, mov/mvn #imm, copies, simple arithmetic and same-unit literals (M15/M16 scanned movw/movt pairs only and so
missed `mvn r3,#0xaf000` = 0xFFF50FFF, the SD0 host). For every load/store whose footprint is exact and lies in
[0xFFF00000, 2^32) the 4 KiB page, direction and site are tallied. A store to MMIO whose DATA register holds an exact
value inside the candidate [0x4D0000,0x640000) or its DMA alias (+0x40000000, FujiMod EXR II soc.json dma-map-02) is a
CANDIDATE_ADDRESS_TO_MMIO hazard. Values formed at run time are invisible to this census (stated limit).
Writes reports/m28-prov/mmio_census.json; refuses to overwrite. Offline. No camera."""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from capstone import arm as A
from m25_tools.exec_units import load_units
from m27_tools import witness_independent as W

OUT = Path('reports/m28-prov/mmio_census.json')
C0, C1, ALIAS = 0x4D0000, 0x640000, 0x40000000


def in_candidate(v):
    return C0 <= v < C1 or C0 + ALIAS <= v < C1 + ALIAS


def sweep(units, E, name, base, data):
    pages = defaultdict(lambda: dict(reads=0, writes=0, sites=[]))
    hazards = []
    regs = {}
    unit = units.unit_of(base)
    for a in range(base, base + len(data) - 3, 4):
        if a in E:
            regs = {}
        i = units.ins(a)
        if i is None:
            regs = {}
            continue
        mem = [o for o in i.operands if o.type == A.ARM_OP_MEM]
        if mem or i.mnemonic.startswith(('ldm', 'stm', 'push', 'pop')):
            fp = W.footprint_capstone(i, regs)
            if fp and fp[0] >= 0xFFF00000 and fp[1] <= 1 << 32:
                page = fp[0] & ~0xFFF
                store = i.mnemonic.startswith(('str', 'stm', 'vstr', 'vstm', 'push'))
                p = pages[page]
                p['writes' if store else 'reads'] += 1
                if len(p['sites']) < 4:
                    p['sites'].append('%#x %s %s' % (a, i.mnemonic, i.op_str))
                if store and i.operands[0].type == A.ARM_OP_REG:
                    v = regs.get(W.REGNUM.get(i.operands[0].reg))
                    if v is not None and in_candidate(v):
                        hazards.append(dict(site=hex(a), insn='%s %s' % (i.mnemonic, i.op_str), mmio=hex(fp[0]), value=hex(v)))
        W.step(units, i, regs, 'strict', unit)
        if W._no_fallthrough(i):
            regs = {}
    return pages, hazards


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    allp, allh, per_unit = defaultdict(lambda: dict(reads=0, writes=0, sites=[], units=[])), [], {}
    for name, base, data in units.units:
        pages, hazards = sweep(units, E, name, base, data)
        per_unit[name] = len(pages)
        for pg, p in pages.items():
            q = allp[pg]
            q['reads'] += p['reads']
            q['writes'] += p['writes']
            q['sites'] = (q['sites'] + p['sites'])[:6]
            q['units'].append(name)
        allh += hazards
        print(name, 'pages', len(pages), 'hazards', len(hazards), flush=True)
    OUT.write_text(json.dumps(dict(schema='m28-mmio-census-1', candidate=[C0, C1], dma_alias=ALIAS, pages_per_unit=per_unit,
                                   pages={hex(k): v for k, v in sorted(allp.items())}, candidate_address_to_mmio=allh), indent=1))


if __name__ == '__main__':
    run()
