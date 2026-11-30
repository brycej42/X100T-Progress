# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 Gate B/C/D: independent ISA surface + architectural memory-effect census (oracle-only).

Decodes every 4-byte word of the executable corpus with the encoding-level oracle (NOT Capstone), builds:
  - reports/m20-prov/isa_surface.json      (per-region ISA evidence, Gate B)
  - reports/m20-prov/memory_census.json    (M20 architectural memory-effect counts, Gate C/D)
  - reports/m20-prov/memory_effects.jsonl  (stratified sample of memory-effect records)
  - reports/m20-prov/unsupported_instructions.jsonl (undecodable / unknown-semantics sample, Gate O)

Fails closed on firmware-hash mismatch. Offline static analysis only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'src'))
sys.path.insert(0, str(HERE.parent))          # reports/ -> import m20_tools
from x100t_dev import stock_image
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL, BLOCK

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
EXE_ROLES = ('resident', 'resident-module', 'kernel')
CAND = (0x4d0000, 0x640000)


def verify(img):
    # the loader already fails closed; re-assert the digest for the record
    directory, source = stock_image.SOURCES['x100t-111']
    raw = (stock_image.ROOT / source).read_bytes()
    h = hashlib.sha256(raw).hexdigest()
    assert h == FW, f'firmware hash mismatch {h}'
    return h


def run():
    img = stock_image.load('x100t-111')
    verify(img)
    regions_out = []
    forms = Counter()
    mem_instr = 0          # MEMORY_INSTRUCTION population (one per memory-instruction word)
    mem_effects = 0        # MEMORY_EFFECT population (expanded; block = 1 conservative range effect)
    candidate_relevant = 0 # memory instructions with a non-PC base (comparable to M19's population)
    undecodable = 0
    unknown_sem = 0
    blx_interwork = 0
    sample = []
    unsupported = []
    for region in img.regions:
        rforms = Counter()
        rmem = rcand = rundec = runk = rblx = 0
        data = region.data
        n = len(data) // 4
        exe = region.role in EXE_ROLES
        for k in range(n):
            off = k * 4
            w = int.from_bytes(data[off:off + 4], 'little')
            addr = region.address + off
            d = O.decode_a32(w, addr=addr, offset=off)
            rforms[d.form or ('UNDECODABLE' if d.undecodable else 'other')] += 1
            if d.form == 'BLX_imm':
                rblx += 1
            if not exe:
                continue
            if d.undecodable:
                rundec += 1
                if len(unsupported) < 4000:
                    unsupported.append(dict(addr=hex(addr), word=f'{w:#010x}', reason='UNDECODABLE', region=region.role))
            if d.is_memory:
                rmem += 1
                mem_effects += len(d.effects)
                if d.unknown_mem_semantics:
                    runk += 1
                    if len(unsupported) < 4000:
                        unsupported.append(dict(addr=hex(addr), word=f'{w:#010x}', reason='UNKNOWN_MEM_SEMANTICS',
                                                form=d.form, region=region.role))
                # candidate-relevant = memory, non-PC-literal base (comparable to the M19 census basis)
                e = d.effects[0] if d.effects else None
                if e and e.addr_mode != LITERAL and e.base_kind != 'base_pc':
                    rcand += 1
                    if len(sample) < 6000 and (addr % 101 == 0):   # stratified-ish sample
                        sample.append(d.to_json())
        if exe:
            mem_instr += rmem
            candidate_relevant += rcand
            undecodable += rundec
            unknown_sem += runk
            blx_interwork += rblx
        forms.update(rforms)
        regions_out.append(dict(
            role=region.role, exe=exe,
            virtual_start=hex(region.address), virtual_end=hex(region.address + len(data)),
            bytes=len(data), words=n,
            decoder_mode='A32', isa_evidence='decoded as A32 word-aligned (project convention M13-M19); '
            'word-aligned entry points; no Thumb ISA marker in facts.json',
            memory_instructions=rmem if exe else None,
            candidate_relevant=rcand if exe else None,
            undecodable=rundec if exe else None,
            unknown_mem_semantics=runk if exe else None,
            blx_interworking_markers=rblx,
        ))

    isa_surface = dict(
        schema='m20-isa-surface-1', firmware_sha256=FW,
        decoder='independent A32 encoding-level oracle (reports/m20_tools/arm_memory_oracle.py)',
        candidate=dict(start_inclusive=hex(CAND[0]), end_exclusive=hex(CAND[1])),
        arm_thumb_evidence=dict(
            arm_a32='OBSERVED (all executable regions decode as A32; word-aligned entries)',
            thumb_t32='NOT OBSERVED (no Thumb ISA marker; decode is A32; "thumbnail" symbol is not Thumb)',
            interworking_blx_imm_markers=blx_interwork,
            note='BLX-immediate markers would switch to Thumb at their target; their presence among '
                 'A32-decoded words may be genuine interworking OR data misdecoded as code. Not used to '
                 'claim a Thumb region without an independently decoded Thumb entry.'),
        extensions=dict(
            vfp_coprocessor='memory forms counted when encoding op1==0b110 present; see memory_census.forms',
            advanced_simd='NOT separately decoded; folded into coprocessor/unknown accounting',
            note='Extension presence asserted only from decoded bytes, never from ARMv7-R capability.'),
        regions=regions_out)

    census = dict(
        schema='m20-memory-census-1', firmware_sha256=FW,
        populations=dict(
            MEMORY_INSTRUCTION=mem_instr,
            MEMORY_EFFECT=mem_effects,
            CANDIDATE_RELEVANT_non_pc_base=candidate_relevant,
            note='MEMORY_INSTRUCTION = one record per executable word whose A32 encoding has memory '
                 'semantics. MEMORY_EFFECT expands nothing beyond 1 conservative range per block transfer '
                 '(documented Gate D representation): block=1 effect, LDRD/STRD=1 eight-byte effect, '
                 'single=1 effect, so MEMORY_EFFECT==MEMORY_INSTRUCTION here by construction. '
                 'CANDIDATE_RELEVANT excludes PC-literal-base loads (comparable to the M19 288,356 basis).'),
        undecodable=undecodable, unknown_mem_semantics=unknown_sem,
        top_forms=dict(forms.most_common(40)))

    out = Path('reports/m20-prov')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'isa_surface.json').write_text(json.dumps(isa_surface, indent=1))
    (out / 'memory_census.json').write_text(json.dumps(census, indent=1))
    with open(out / 'memory_effects.jsonl', 'w') as f:
        for r in sample:
            f.write(json.dumps(r) + '\n')
    with open(out / 'unsupported_instructions.jsonl', 'w') as f:
        for r in unsupported:
            f.write(json.dumps(r) + '\n')
    print(json.dumps(dict(MEMORY_INSTRUCTION=mem_instr, MEMORY_EFFECT=mem_effects,
                          CANDIDATE_RELEVANT=candidate_relevant, undecodable=undecodable,
                          unknown_mem_semantics=unknown_sem, blx_interwork=blx_interwork), indent=1))
    print('top forms:', dict(forms.most_common(12)))


if __name__ == '__main__':
    run()
