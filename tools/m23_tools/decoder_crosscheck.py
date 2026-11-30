# SPDX-License-Identifier: GPL-2.0-or-later
"""M23 Gate 3: independent re-decode cross-check + undecodable-word categorization.

(1) CROSS-CHECK: for every executable word, compare the encoding-level oracle's is_memory verdict against a
    COMPREHENSIVE Capstone memory-mnemonic detector (not just the 8 M19 forms: includes VFP/NEON, coprocessor,
    exclusive, block, dual, signed, prefetch). Categorize agreement/disagreement. Any CAPSTONE_MEM_ONLY word is
    a memory form the oracle might MISS -> investigated. This validates oracle completeness.
(2) UNDECODABLE: take the words Capstone (ARM mode) cannot decode and attempt a Thumb-mode decode, categorizing
    them valid-Thumb vs truly-undecodable. (The ISA surface is A32; this tests whether the 40,827 hide Thumb code.)

Writes reports/m23-prov/decoder_crosscheck.json. Fails closed on firmware hash. Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL
from x100t_dev import stock_image

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
EXE = ('resident', 'resident-module', 'kernel')
MD_ARM = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM); MD_ARM.detail = True
MD_THUMB = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB); MD_THUMB.detail = True

# comprehensive memory-mnemonic prefixes (Capstone ARM), covering every load/store family
MEM_PREFIX = ('ldr', 'str', 'ldm', 'stm', 'push', 'pop', 'vldr', 'vstr', 'vldm', 'vstm',
              'vld', 'vst', 'ldc', 'stc', 'swp', 'pld', 'pli', 'ldrex', 'strex')


def capstone_is_memory(ins):
    if ins is None:
        return None
    mn = ins.mnemonic
    return any(mn.startswith(p) for p in MEM_PREFIX)


def run(out_dir='reports/m23-prov'):
    img = stock_image.load('x100t-111')
    directory, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'

    cat = Counter()
    cap_only_forms = Counter()      # Capstone says memory, oracle does not -> potential oracle miss
    oracle_only = Counter()
    thumb_recovered = 0
    thumb_still_undec = 0
    cap_only_samples = []
    for r in img.regions:
        if r.role not in EXE:
            continue
        data = r.data
        for off in range(0, len(data) - 3, 4):
            wb = data[off:off + 4]; w = int.from_bytes(wb, 'little'); addr = r.address + off
            od = O.decode_a32(w, addr=addr)
            o_mem = od.is_memory and od.effects and not (
                od.effects[0].addr_mode == LITERAL or od.effects[0].base_kind == 'base_pc')
            ins = next(MD_ARM.disasm(wb, addr), None)
            c_mem = capstone_is_memory(ins)
            # candidate-relevant capstone memory excludes PC-BASE accesses, matching the oracle's base logic:
            #  - single transfer: base is in brackets -> "[pc" (e.g. ldr r0,[pc,#imm]); a leading "pc" is the
            #    DESTINATION (ldr pc,[r1]) and does NOT exclude (base is r1, candidate-relevant);
            #  - block/VFP-multi (ldm/stm/vldm/vstm): base is the FIRST operand -> op_str starts with "pc".
            if c_mem and ins is not None:
                mn = ins.mnemonic
                is_multi = mn.startswith(('ldm', 'stm', 'vldm', 'vstm'))
                if '[pc' in ins.op_str or (is_multi and ins.op_str.startswith('pc')):
                    c_mem = False
            if ins is None:
                cat['CAPSTONE_UNDECODED'] += 1
                # attempt thumb decode of this word (two 16-bit halves)
                t = next(MD_THUMB.disasm(wb, addr), None)
                if t is not None:
                    thumb_recovered += 1
                else:
                    thumb_still_undec += 1
                continue
            if o_mem and c_mem:
                cat['BOTH_MEMORY'] += 1
            elif o_mem and not c_mem:
                cat['ORACLE_ONLY'] += 1
                oracle_only[od.form] += 1
            elif c_mem and not o_mem:
                cat['CAPSTONE_MEM_ONLY'] += 1
                cap_only_forms[ins.mnemonic] += 1
                if len(cap_only_samples) < 200:
                    cap_only_samples.append(dict(addr=hex(addr), word=f'{w:#010x}',
                                                 capstone=f'{ins.mnemonic} {ins.op_str}', oracle_form=od.form))
            else:
                cat['BOTH_NON_MEMORY'] += 1

    summary = dict(schema='m23-decoder-crosscheck-1', firmware_sha256=FW,
                   categories=dict(cat),
                   capstone_mem_only_total=cat['CAPSTONE_MEM_ONLY'],
                   capstone_mem_only_forms=dict(cap_only_forms.most_common(30)),
                   capstone_mem_only_samples=cap_only_samples[:40],
                   oracle_only_forms=dict(oracle_only.most_common(15)),
                   undecodable=dict(capstone_arm_undecoded=cat['CAPSTONE_UNDECODED'],
                                    thumb_decodable=thumb_recovered, thumb_also_undecodable=thumb_still_undec),
                   interpretation='CAPSTONE_MEM_ONLY = words Capstone decodes to a memory mnemonic the oracle does '
                   'NOT classify as a candidate-relevant memory effect. A small/explained count means the oracle '
                   'is complete for candidate-relevant forms. ORACLE_ONLY = oracle decodes a memory form where '
                   'Capstone picked a different/non-memory decode (data-as-code or form coverage). Thumb-decodable '
                   'undecodable words are NOT proven Thumb code - the region is A32 (ISA surface); this only tests '
                   'whether the bytes COULD form a Thumb instruction.')
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / 'decoder_crosscheck.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ('categories', 'capstone_mem_only_total', 'undecodable')}, indent=1))
    print('capstone_mem_only_forms:', json.dumps(summary['capstone_mem_only_forms']))


if __name__ == '__main__':
    run()
