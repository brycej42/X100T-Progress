# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 Gate E: differential census - M19 (Capstone-derived) vs M20 (independent oracle), per executable word.

For every 4-byte word of the executable corpus we compute:
  - the M19 verdict: candidate-relevant memory access iff Capstone decodes it, its mnemonic is one of the
    eight M19 MEM forms, and its MEM operand's base is not PC (exactly the M19 census rule);
  - the M20 verdict: the encoding-level oracle's is_memory with a non-PC-literal base.
Each word is placed in exactly one category; counts sum to the total word count (no silent omission).

Writes reports/m20-prov/{m19_vs_m20_summary.json, m19_vs_m20_census.jsonl (sampled), population_reconciliation.json}.
Fails closed on firmware hash. Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'src'))
sys.path.insert(0, str(HERE.parent))
import capstone
from capstone import arm
from x100t_dev import stock_image
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
EXE_ROLES = ('resident', 'resident-module', 'kernel')
MEM8 = {'ldr', 'str', 'ldrb', 'strb', 'ldrh', 'strh', 'ldrd', 'strd'}   # the M19 memory mnemonics
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True


def m19_verdict(word_bytes, addr):
    """Replicate M19's candidate-relevant memory test from Capstone, exactly."""
    ins = next(MD.disasm(word_bytes, addr), None)
    if ins is None:
        return False, None, 'CAPSTONE_UNDECODED'
    if ins.mnemonic not in MEM8:
        return False, ins.mnemonic, 'NON_MEM_MNEMONIC'
    memops = [o for o in ins.operands if o.type == arm.ARM_OP_MEM]
    if not memops:
        return False, ins.mnemonic, 'NO_MEM_OPERAND'
    if memops[0].mem.base == arm.ARM_REG_PC:
        return False, ins.mnemonic, 'PC_BASE'
    return True, ins.mnemonic, 'MEM'


def m20_verdict(word, addr):
    d = O.decode_a32(word, addr=addr)
    if not d.is_memory:
        return False, d
    e = d.effects[0] if d.effects else None
    if e and (e.addr_mode == LITERAL or e.base_kind == 'base_pc'):
        return False, d
    return True, d


def run(limit=None, out_dir='reports/m20-prov'):
    img = stock_image.load('x100t-111')
    directory, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'

    cat = Counter()
    m20_only_forms = Counter()
    m19_only_reasons = Counter()
    semantics_differ = Counter()
    sample = []
    total_words = 0
    for region in img.regions:
        if region.role not in EXE_ROLES:
            continue
        data = region.data
        n = len(data) // 4
        for k in range(n):
            if limit and total_words >= limit:
                break
            off = k * 4
            wb = data[off:off + 4]
            w = int.from_bytes(wb, 'little')
            addr = region.address + off
            total_words += 1
            m19_mem, m19_mnem, m19_reason = m19_verdict(wb, addr)
            m20_mem, d = m20_verdict(w, addr)

            if m19_mem and m20_mem:
                # both candidate-relevant memory; compare width
                e = d.effects[0]
                cap_w = {'ldr': 4, 'str': 4, 'ldrb': 1, 'strb': 1, 'ldrh': 2, 'strh': 2, 'ldrd': 8, 'strd': 8}.get(m19_mnem)
                if cap_w == e.width:
                    cat['BOTH_MEMORY_AGREE'] += 1
                else:
                    cat['WIDTH_DISAGREEMENT'] += 1
                    semantics_differ[f'{m19_mnem}:{cap_w}->{e.width}'] += 1
                    if len(sample) < 8000:
                        sample.append(dict(addr=hex(addr), word=f'{w:#010x}', cat='WIDTH_DISAGREEMENT',
                                           m19=m19_mnem, m19_w=cap_w, m20_form=d.form, m20_w=e.width))
            elif m20_mem and not m19_mem:
                cat['M20_ONLY'] += 1
                m20_only_forms[d.form] += 1
                if len(sample) < 8000 and total_words % 37 == 0:
                    sample.append(dict(addr=hex(addr), word=f'{w:#010x}', cat='M20_ONLY', m20_form=d.form,
                                       m19_reason=m19_reason))
            elif m19_mem and not m20_mem:
                cat['M19_ONLY'] += 1
                m19_only_reasons[f'{m19_mnem}|{d.form}'] += 1
                if len(sample) < 8000:
                    sample.append(dict(addr=hex(addr), word=f'{w:#010x}', cat='M19_ONLY', m19=m19_mnem,
                                       m20_form=d.form, m20_undec=d.undecodable))
            else:
                # neither candidate-relevant; distinguish undecoded accounting
                if d.undecodable and m19_reason == 'CAPSTONE_UNDECODED':
                    cat['BOTH_UNDECODED'] += 1
                elif d.undecodable or m19_reason == 'CAPSTONE_UNDECODED':
                    cat['ONE_UNDECODED'] += 1
                else:
                    cat['BOTH_NON_MEMORY'] += 1

    total_cat = sum(cat.values())
    summary = dict(
        schema='m20-census-diff-1', firmware_sha256=FW,
        total_words=total_words, categorized=total_cat, accounting_complete=(total_words == total_cat),
        categories=dict(cat),
        m20_candidate_relevant=cat['BOTH_MEMORY_AGREE'] + cat['WIDTH_DISAGREEMENT'] + cat['M20_ONLY'],
        m19_candidate_relevant=cat['BOTH_MEMORY_AGREE'] + cat['WIDTH_DISAGREEMENT'] + cat['M19_ONLY'],
        m20_only_top_forms=dict(m20_only_forms.most_common(20)),
        m19_only_top=dict(m19_only_reasons.most_common(20)),
        width_disagreement_top=dict(semantics_differ.most_common(20)),
        note='Both decoders run over the SAME words with NO code/data separation; the executable corpus is '
             'largely data (padding/tables) misdecoded as code by both. The categories measure DECODER '
             'disagreement and class coverage, not a proven instruction stream. M20_ONLY is dominated by '
             'memory classes the M19 census never enumerated (LDM/STM/PUSH/POP/coproc/LDREX/SWP/LDRS*).')
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'm19_vs_m20_summary.json').write_text(json.dumps(summary, indent=1))
    with open(out / 'm19_vs_m20_census.jsonl', 'w') as f:
        for r in sample:
            f.write(json.dumps(r) + '\n')
    recon = dict(
        schema='m20-population-reconciliation-1', firmware_sha256=FW,
        m19_reported_candidate_population=288356,
        m20_independent_candidate_population=summary['m20_candidate_relevant'],
        delta=summary['m20_candidate_relevant'] - 288356,
        decomposition=dict(
            both_agree=cat['BOTH_MEMORY_AGREE'], width_disagreement=cat['WIDTH_DISAGREEMENT'],
            m20_only_new_classes=cat['M20_ONLY'], m19_only=cat['M19_ONLY']),
        m19_candidate_population_recomputed=summary['m19_candidate_relevant'],
        m19_recompute_vs_reported=summary['m19_candidate_relevant'] - 288356,
        note='If m19_recompute_vs_reported != 0, the word-level replication of the M19 rule differs from '
             'M19 reported 288,356; the gap is explained by M19 counting per-function-walk occurrences '
             '(a word inside a capped function is still counted once) vs this word-level pass. Both are '
             'reported; neither is called the true population.')
    (out / 'population_reconciliation.json').write_text(json.dumps(recon, indent=1))
    print(json.dumps({k: summary[k] for k in ('total_words', 'accounting_complete', 'categories',
                                              'm20_candidate_relevant', 'm19_candidate_relevant')}, indent=1))
    print('M20_ONLY forms:', json.dumps(summary['m20_only_top_forms']))


if __name__ == '__main__':
    lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    run(lim)
