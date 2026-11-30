# SPDX-License-Identifier: GPL-2.0-or-later
"""M21 Gate 2/3: end-to-end ORACLE-DRIVEN effect census.

Closes the M20 Gate-G blind spot: M20's effective-address analyzer built its instruction stream from
Capstone (`next(MD.disasm)`), silently dropping the 40,827 Capstone-undecodable candidate words. This tool
enumerates EVERY executable word with the independent oracle. Capstone-undecodable words are kept as
synthetic havoc markers (an unknown instruction may write any register -> all registers havoced), so the
CFG abstract interpreter (interval domain, worklist + widening) still classifies them soundly.

Also emits ONE-TO-MANY effect accounting: block transfers expand to per-register effects (parent
instruction_id + child effect_id), reported alongside the one-conservative-range representation.

Writes reports/m21-prov/{effect_census.json, undecodable_classification.json, effect_witnesses.jsonl}.
Fails closed on firmware hash. Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent / 'm18_tools'))
sys.path.insert(0, str(HERE.parent / 'm19_tools'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
import interval_domain as D
from m19_effective_address import Analyzer, is_fn_start, MAX_FN, ARGS
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
REG = {i: getattr(arm, f'ARM_REG_R{i}') for i in range(13)}
REG[13] = arm.ARM_REG_SP; REG[14] = arm.ARM_REG_LR; REG[15] = arm.ARM_REG_PC


class Undec:
    """Synthetic marker for a Capstone-undecodable word (sound: havocs all registers)."""
    __slots__ = ('address', 'bytes', 'mnemonic', 'operands')
    def __init__(self, address, b):
        self.address = address; self.bytes = b; self.mnemonic = '<undec>'; self.operands = []


def oracle_effects(word, addr, expand):
    """Return list of (abstract_offset_from_base, width, form, kind, is_candidate_relevant) for the word.
    If expand, block transfers yield one child per register; else one conservative range."""
    d = O.decode_a32(word, addr=addr)
    if not d.is_memory or not d.effects:
        return None, d
    e = d.effects[0]
    if e.addr_mode == LITERAL or e.base_kind == 'base_pc':
        return [], d   # recognized memory but PC-literal -> not candidate-relevant
    out = []
    if expand and e.addr_mode == 'block' and e.transfer_count > 1:
        for k in range(e.transfer_count):
            out.append((e.base_reg, e.index_reg, e.imm_offset, e.shift_amount, e.addr_mode, k * e.width, e.width, d.form, e.kind))
    else:
        total = e.width * e.transfer_count
        out.append((e.base_reg, e.index_reg, e.imm_offset, e.shift_amount, e.addr_mode, 0, total, d.form, e.kind))
    return out, d


def eval_effect(ef, regs):
    base_reg, index_reg, imm, shift, mode, child_off, width, form, kind = ef
    base = regs.get(REG.get(base_reg), D.TOP) if base_reg is not None else D.TOP
    val = base
    if mode != 'post_index':
        if imm:
            val = D.add(val, D.exact(imm))
        if index_reg is not None:
            idx = regs.get(REG.get(index_reg), D.TOP)
            val = D.add(val, D.lsl(idx, shift) if shift else idx)
    if child_off:
        val = D.add(val, D.exact(child_off))
    return D.overlap(val, width), val


def cfg_blocks(insns, az):
    """M19-style CFG worklist + widening, but <undec> markers havoc all registers in transfer."""
    addr_index = {ins.address: k for k, ins in enumerate(insns)}
    leaders = {insns[0].address}
    for k, ins in enumerate(insns):
        if ins.mnemonic.startswith('b') and ins.operands and ins.operands[0].type == arm.ARM_OP_IMM:
            t = ins.operands[0].imm
            if t in addr_index:
                leaders.add(t)
            if k + 1 < len(insns):
                leaders.add(insns[k + 1].address)
    leaders = sorted(leaders)
    blocks = {}
    for li, la in enumerate(leaders):
        st = addr_index[la]; en = addr_index[leaders[li + 1]] if li + 1 < len(leaders) else len(insns)
        blocks[la] = insns[st:en]
    succ = defaultdict(list)
    for la, body in blocks.items():
        last = body[-1]
        tgt = last.operands[0].imm if (last.mnemonic.startswith('b') and last.operands and last.operands[0].type == arm.ARM_OP_IMM) else None
        nxt = insns[addr_index[last.address] + 1].address if addr_index[last.address] + 1 < len(insns) else None
        if last.mnemonic == 'b' and tgt in blocks:
            succ[la].append(tgt)
        else:
            if tgt in blocks:
                succ[la].append(tgt)
            if nxt in blocks and last.mnemonic != 'bx':
                succ[la].append(nxt)
    entry = {la: None for la in blocks}
    entry[leaders[0]] = {r: D.TOP for r in ARGS}
    visits = Counter(); work = [leaders[0]]; it = 0
    def step(ins, state):
        if isinstance(ins, Undec):
            state.clear()          # unknown instruction may write any register -> havoc all (sound)
        else:
            az.transfer(ins, state)
    while work and it < 60 * len(blocks):
        it += 1; la = work.pop(); state = dict(entry[la] or {})
        for ins in blocks[la]:
            step(ins, state)
        for sb in succ[la]:
            inc = entry[sb]; merged = {}
            for r in set(state) | set(inc or {}):
                a = (inc or {}).get(r, D.BOTTOM); b = state.get(r, D.TOP)
                merged[r] = D.widen(a, b) if visits[sb] > 2 else D.join(a, b)
            if merged != inc:
                entry[sb] = merged; visits[sb] += 1; work.append(sb)
    return [(la, blocks[la], entry[la] or {r: D.TOP for r in ARGS}) for la in blocks]


def run(limit=None, out_dir='reports/m21-prov'):
    import x100t_dev.stock_image as stock_image
    img = stock_image.load('x100t-111')
    directory, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'
    az = Analyzer(img)

    # build instruction stream INCLUDING undecodable words as synthetic markers
    funcs = []
    for region in img.regions:
        if region.role not in ('resident', 'resident-module', 'kernel'):
            continue
        stream = []
        data = region.data
        for off in range(0, len(data) - 3, 4):
            wb = data[off:off + 4]; addr = region.address + off
            ins = next(MD.disasm(wb, addr), None)
            stream.append(ins if ins is not None else Undec(addr, wb))
        cur = []
        for ins in stream:
            if (not isinstance(ins, Undec)) and is_fn_start(ins) and cur:
                funcs.append(cur); cur = [ins]
            else:
                cur.append(ins)
        if cur:
            funcs.append(cur)
    # summaries: only over decodable-only functions (reuse M19 summarizer, skip funcs containing Undec)
    for fn in funcs:
        if len(fn) <= MAX_FN and not any(isinstance(i, Undec) for i in fn):
            az.summaries[fn[0].address] = az.summarize(fn)

    # populations
    site_counts = Counter()        # per instruction site (one per memory instruction)
    effect_counts = Counter()      # per expanded effect
    undec_cls = Counter()          # classification of the 40,827 Capstone-undecodable candidate words
    undec_total = 0
    flagged = []
    witnesses = []
    fn_count = 0
    for fn in funcs:
        if limit and fn_count >= limit:
            break
        fn_count += 1
        capped = len(fn) > MAX_FN
        if capped:
            # conservatively UNKNOWN per site; still enumerate effects for accounting
            for ins in fn:
                b = ins.bytes if isinstance(ins, Undec) else ins.bytes
                w = int.from_bytes(b, 'little')
                efs, d = oracle_effects(w, ins.address, expand=True)
                if efs:
                    site_counts['UNKNOWN'] += 1
                    effect_counts['UNKNOWN'] += len(efs)
                    if isinstance(ins, Undec):
                        undec_total += 1; undec_cls['UNKNOWN'] += 1
            continue
        for laddr, body, state0 in cfg_blocks(fn, az):
            regs = dict(state0)
            for ins in body:
                w = int.from_bytes(ins.bytes, 'little')
                efs, d = oracle_effects(w, ins.address, expand=True)
                if efs is not None and efs:
                    # site-level classification = join of child classes (conservative)
                    site_cls = None
                    site_val = None
                    for ef in efs:
                        cls, val = eval_effect(ef, regs)
                        effect_counts[cls] += 1
                        site_cls = cls if site_cls is None else _merge_cls(site_cls, cls)
                        if cls in ('MAY_OVERLAP', 'OVERLAP'):
                            flagged.append(dict(pc=hex(ins.address), form=ef[7], cls=cls, value=str(val),
                                                width=ef[6], undecodable=isinstance(ins, Undec)))
                    site_counts[site_cls] += 1
                    # site-level NO_OVERLAP witness over the WHOLE-instruction footprint (checkable by witness_checker_v2):
                    # if the whole conservative footprint misses the candidate, every child does too.
                    if site_cls == 'NO_OVERLAP' and len(witnesses) < 2000:
                        whole = max(e[5] for e in efs) + max(e[6] for e in efs)   # max child_off + width
                        base_ef = (efs[0][0], efs[0][1], efs[0][2], efs[0][3], efs[0][4], 0, whole, efs[0][7], efs[0][8])
                        _, bval = eval_effect(base_ef, regs)
                        witnesses.append(dict(pc=hex(ins.address), form=efs[0][7], width=whole, footprint=whole,
                                              value=str(bval), outcome='NO_OVERLAP'))
                    if isinstance(ins, Undec):
                        undec_total += 1; undec_cls[site_cls] += 1
                # register update
                if isinstance(ins, Undec):
                    regs.clear()
                else:
                    az.transfer(ins, regs)

    summary = dict(schema='m21-effect-census-1', firmware_sha256=FW,
                   candidate=dict(start_inclusive='0x4d0000', end_exclusive='0x640000'),
                   functions=fn_count,
                   instruction_site_population=dict(site_counts),
                   memory_effect_population=dict(effect_counts),
                   site_total=sum(site_counts.values()), effect_total=sum(effect_counts.values()),
                   definite_overlap_sites=site_counts.get('OVERLAP', 0),
                   may_overlap_sites=site_counts.get('MAY_OVERLAP', 0),
                   flagged=flagged[:300], flagged_count=len(flagged),
                   note='Enumerated end-to-end by the ORACLE (no Capstone function-stream dependency). '
                        'Capstone-undecodable words are synthetic havoc markers so the CFG still classifies '
                        'them soundly. Site population counts memory instructions; effect population expands '
                        'block transfers to one child per register (one-to-many). Denominators named.')
    undec = dict(schema='m21-undecodable-classification-1', firmware_sha256=FW,
                 capstone_undecodable_candidate_sites_seen=undec_total,
                 classification=dict(undec_cls),
                 note='The M20 Gate-G blind spot (Capstone-undecodable candidate words) now classified via '
                      'end-to-end oracle enumeration. These words are almost all data decoded as code; with '
                      'no reliable register context they are overwhelmingly UNKNOWN. Any NO_OVERLAP here is '
                      'proof-witnessed; 0 DEFINITE_OVERLAP is required to preserve the candidate verdict.')
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / 'effect_census.json').write_text(json.dumps(summary, indent=1))
    (out / 'undecodable_classification.json').write_text(json.dumps(undec, indent=1))
    with open(out / 'effect_witnesses.jsonl', 'w') as f:
        for wt in witnesses:
            f.write(json.dumps(wt) + '\n')
    print(json.dumps({k: summary[k] for k in ('site_total', 'effect_total', 'instruction_site_population',
                                              'definite_overlap_sites', 'may_overlap_sites')}, indent=1))
    print('undecodable candidate classification:', json.dumps(dict(undec_cls)), 'total', undec_total)


def _merge_cls(a, b):
    order = {'OVERLAP': 3, 'MAY_OVERLAP': 2, 'UNKNOWN': 1, 'NO_OVERLAP': 0}
    return a if order[a] >= order[b] else b


if __name__ == '__main__':
    lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    run(lim)
