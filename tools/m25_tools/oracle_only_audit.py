# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 2: per-record audit of the ORACLE_ONLY disagreement set (oracle says candidate-relevant memory,
Capstone decodes the same word to a non-memory mnemonic).

Each record keeps: firmware address, raw word, oracle interpretation, Capstone interpretation, ISA assumption
(A32), condition field, architectural field class (reports/m25_tools/coproc_fields.py), potential read/write,
width/address expression, region evidence (the upstream fujimod X100T unit table: name + executable flag),
a classification, the evidence used, and a confidence. Nothing is removed from the census: this is
annotation. The production oracle is NOT changed in M25 (baseline preservation); its coprocessor over-count is
quantified here and scheduled for an oracle-v2 recount.

Writes reports/m25-prov/oracle_only_records.jsonl (one record per word) and oracle_only_summary.json.
Fails closed on firmware hash. Offline only. No camera.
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
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL
from m25_tools.coproc_fields import coproc_class, block_pc_footprint
from x100t_dev import stock_image

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
CAND = (0x4D0000, 0x640000)
MEM_PREFIX = ('ldr', 'str', 'ldm', 'stm', 'push', 'pop', 'vldr', 'vstr', 'vldm', 'vstm', 'vld', 'vst', 'ldc', 'stc',
              'swp', 'pld', 'pli', 'ldrex', 'strex')
UPSTREAM = 'reports/m25-prov/upstream/fujimod_HEAD_x100t_111_boot-patch.generated.json'


def capstone_memory(ins):
    if ins is None:
        return None
    if not ins.mnemonic.startswith(MEM_PREFIX):
        return False
    multi = ins.mnemonic.startswith(('ldm', 'stm', 'vldm', 'vstm'))
    return not ('[pc' in ins.op_str or (multi and ins.op_str.startswith('pc')))


def run(out_dir='reports/m25-prov'):
    img = stock_image.load('x100t-111')
    _, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'
    units = json.loads(Path(UPSTREAM).read_text())['units']

    def unit_of(a):
        for u in units:
            if u['address'] <= a < u['address'] + u['size']:
                return u['name'], u['executable']
        return None, None

    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    md.detail = True
    recs = []
    for r in img.regions:
        if r.role not in ('resident', 'resident-module', 'kernel'):
            continue
        d = r.data
        for off in range(0, len(d) - 3, 4):
            wb = d[off:off + 4]
            w = int.from_bytes(wb, 'little')
            addr = r.address + off
            od = O.decode_a32(w, addr=addr)
            if not (od.is_memory and od.effects):
                continue
            e = od.effects[0]
            if e.addr_mode == LITERAL or e.base_kind == 'base_pc':
                continue
            ins = next(md.disasm(wb, addr), None)
            if ins is None or capstone_memory(ins):
                continue                                   # not ORACLE_ONLY
            cond = (w >> 28) & 0xF
            uname, uexec = unit_of(addr)
            op = (w >> 25) & 0x7
            evidence = []
            footprint = None
            if op == 0b110:
                fclass, fmem = coproc_class(w)
                evidence.append('A32 coprocessor-space op1 field = %s' % fclass)
            elif op == 0b100:
                fp = block_pc_footprint(w, addr)
                fclass, fmem = ('PC_BASE_BLOCK_TRANSFER', True) if fp else ('BLOCK_TRANSFER', True)
                if fp:
                    footprint = [hex(fp[0]), hex(fp[1])]
                    evidence.append('Rn=PC: exact footprint [%s,%s)' % (footprint[0], footprint[1]))
                    if (w >> 21) & 1:
                        evidence.append('writeback with Rn=PC is UNPREDICTABLE')
            elif op == 0b000 and od.form.startswith(('SWP', 'STREX', 'LDREX')):
                fclass, fmem = od.form, True
                evidence.append('synchronization encoding (bits[27:23]=0001x, bits[7:4]=1001)')
            else:
                fclass, fmem = od.form, True
            if uexec is False:
                evidence.append('upstream fujimod unit %s is executable=false (data region)' % uname)
            elif uexec is True:
                evidence.append('upstream fujimod unit %s is executable=true' % uname)
            if not fmem:
                classification = 'REGISTER_ONLY_OR_UNDEFINED_ORACLE_OVERCOUNT'
                confidence = 'high'              # architectural field decode agrees with Capstone
            elif uexec is False:
                classification = 'MEMORY_ENCODING_IN_UPSTREAM_DATA_REGION'
                confidence = 'medium'            # upstream says data; we do not prove non-execution
            else:
                classification = 'MEMORY_ENCODING_IN_EXECUTABLE_REGION_UNRESOLVED'
                confidence = 'low'
            cand_hit = None
            if footprint:
                lo, hi = int(footprint[0], 16), int(footprint[1], 16)
                cand_hit = lo < CAND[1] and CAND[0] < hi
            recs.append(dict(addr=hex(addr), word='%#010x' % w, isa='A32', cond=hex(cond),
                             oracle=dict(form=od.form, kind=e.kind, width=e.width, count=e.transfer_count,
                                         base_reg=e.base_reg, addr_mode=e.addr_mode),
                             capstone='%s %s' % (ins.mnemonic, ins.op_str),
                             field_class=fclass, architectural_memory=fmem,
                             region=uname, region_executable_upstream=uexec,
                             exact_footprint=footprint, exact_footprint_hits_candidate=cand_hit,
                             classification=classification, confidence=confidence, evidence=evidence,
                             census_treatment='retained as counted memory effect (conservative); no record removed'))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'oracle_only_records.jsonl', 'w') as f:
        for x in recs:
            f.write(json.dumps(x) + '\n')
    summ = dict(schema='m25-oracle-only-audit-1', firmware_sha256=FW, total=len(recs),
                by_classification=dict(Counter(x['classification'] for x in recs)),
                by_field_class=dict(Counter(x['field_class'] for x in recs).most_common()),
                by_region=dict(Counter('%s(exec=%s)' % (x['region'], x['region_executable_upstream']) for x in recs)),
                pc_base_blocks=sum(1 for x in recs if x['exact_footprint']),
                pc_base_blocks_hitting_candidate=sum(1 for x in recs if x['exact_footprint_hits_candidate']),
                cond_AL=sum(1 for x in recs if x['cond'] == '0xe'))
    (out / 'oracle_only_summary.json').write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    run()
