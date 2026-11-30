# SPDX-License-Identifier: GPL-2.0-or-later
"""M22 Gate 2: effect-to-site census with per-effect RECORDS, conservation, and effect-level witnessing.

Builds on the M21 end-to-end oracle census (reports/m21_tools/effect_census.py) but emits, for every memory
EFFECT, a record: instruction address, site_id, effect type (read/write), base register (or literal), offset,
bit-width, endianness, and the abstract memory range. It then:
  - CONSERVATION: for each site, sum(effect widths) == site footprint (block = count*4) -> counted, must be 0 violations;
  - EFFECT-LEVEL classification: each effect's candidate overlap over its own footprint;
  - WITNESS SET: samples NO_OVERLAP effects for the independent effect-level checker (witness_checker_effect).

The full per-effect table is ~4.97M rows (regenerable, not stored in bulk per the repo's no-bulk-output rule);
a stratified sample is written to reports/m22-prov/effect_records_sample.jsonl. Full aggregate counts and the
conservation result cover ALL effects. Fails closed on firmware hash. Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent / 'm19_tools'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
import interval_domain as D
from m19_effective_address import Analyzer, is_fn_start, MAX_FN, ARGS
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL
from m21_tools.effect_census import Undec, cfg_blocks, oracle_effects, eval_effect, REG

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
CAND = (0x4d0000, 0x640000)


def site_id(addr, word):
    return hashlib.sha256(f'{FW}|A32|{addr:#x}|{word:#010x}'.encode()).hexdigest()[:16]


def run(limit=None, out_dir='reports/m22-prov', sample_every=997, witness_cap=5000):
    import x100t_dev.stock_image as stock_image
    img = stock_image.load('x100t-111')
    directory, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'
    az = Analyzer(img)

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
    for fn in funcs:
        if len(fn) <= MAX_FN and not any(isinstance(i, Undec) for i in fn):
            az.summaries[fn[0].address] = az.summarize(fn)

    site_total = 0
    effect_total = 0
    effect_cls = Counter()
    conservation_violations = 0
    sample = []
    witnesses = []
    fn_count = 0
    for fn in funcs:
        if limit and fn_count >= limit:
            break
        fn_count += 1
        capped = len(fn) > MAX_FN
        block_states = [(None, fn, {r: D.TOP for r in ARGS})] if capped else cfg_blocks(fn, az)
        for laddr, body, state0 in block_states:
            regs = dict(state0) if not capped else {}
            for ins in body:
                w = int.from_bytes(ins.bytes, 'little')
                efs, d = oracle_effects(w, ins.address, expand=True)
                if not efs:
                    if not capped and not isinstance(ins, Undec):
                        az.transfer(ins, regs)
                    elif isinstance(ins, Undec):
                        regs.clear()
                    continue
                site_total += 1
                sid = site_id(ins.address, w)
                # site footprint (conservative total) = max child offset + max width
                site_fp = max(e[5] for e in efs) + max(e[6] for e in efs)
                width_sum = 0
                for ef in efs:
                    effect_total += 1
                    base_reg, index_reg, imm, shift, mode, child_off, width, form, kind = ef
                    width_sum += width
                    cls, val = eval_effect(ef, regs if not capped else {})
                    effect_cls[cls] += 1
                    # abstract memory range
                    rng = None
                    if val[0] == 'exact':
                        rng = [val[1], (val[1] + width - 1) & 0xffffffff]
                    elif val[0] == 'ival':
                        rng = [val[1], (val[2] + width - 1) & 0xffffffff]
                    if (site_total + effect_total) % sample_every == 0 and len(sample) < 6000:
                        sample.append(dict(site_id=sid, addr=hex(ins.address), effect_type=kind,
                                           base_register=(base_reg if base_reg is not None else 'literal'),
                                           index_register=index_reg, offset=imm, child_offset=child_off,
                                           bit_width=width * 8, byte_width=width, endianness='little',
                                           form=form, abstract_value=str(val), memory_range=rng,
                                           classification=cls))
                    if cls == 'NO_OVERLAP' and len(witnesses) < witness_cap:
                        witnesses.append(dict(site_id=sid, addr=hex(ins.address), form=form,
                                              base_register=base_reg, child_offset=child_off, width=width,
                                              abstract_value=str(val), outcome='NO_OVERLAP'))
                # conservation: sum of child widths must equal the site footprint
                # (single effect: width==footprint; block of N words: N*4 == footprint)
                if mode == 'block' or (len(efs) > 1):
                    if width_sum != site_fp:
                        conservation_violations += 1
                else:
                    if efs[0][6] != site_fp:
                        conservation_violations += 1
                if not capped and not isinstance(ins, Undec):
                    az.transfer(ins, regs)
                elif isinstance(ins, Undec):
                    regs.clear()

    summary = dict(schema='m22-effect-records-1', firmware_sha256=FW,
                   candidate=dict(start_inclusive=hex(CAND[0]), end_exclusive=hex(CAND[1])),
                   functions=fn_count, site_total=site_total, effect_total=effect_total,
                   effect_classification=dict(effect_cls),
                   effect_definite_overlap=effect_cls.get('OVERLAP', 0),
                   effect_may_overlap=effect_cls.get('MAY_OVERLAP', 0),
                   conservation_violations=conservation_violations,
                   conservation_ok=(conservation_violations == 0),
                   sample_records=len(sample), witness_sample=len(witnesses),
                   note='Per-effect census. CONSERVATION: for every site sum(effect widths)==site footprint '
                        '(block=count*4). Full per-effect table (~4.97M rows) is regenerable and sampled for '
                        'storage; aggregate counts + conservation cover ALL effects. Effect-level overlap uses '
                        'each effect\'s own footprint; DEFINITE_OVERLAP must be 0 to preserve the verdict.')
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / 'effect_records_summary.json').write_text(json.dumps(summary, indent=1))
    with open(out / 'effect_records_sample.jsonl', 'w') as f:
        for r in sample:
            f.write(json.dumps(r) + '\n')
    with open(out / 'effect_witnesses.jsonl', 'w') as f:
        for wt in witnesses:
            f.write(json.dumps(wt) + '\n')
    print(json.dumps({k: summary[k] for k in ('site_total', 'effect_total', 'effect_classification',
                                              'effect_definite_overlap', 'effect_may_overlap',
                                              'conservation_ok', 'conservation_violations')}, indent=1))


if __name__ == '__main__':
    # M25: --out-dir is REQUIRED. The M23 incident came from this CLI silently defaulting to the historical
    # reports/m22-prov directory and overwriting its witness/summary files. Never default to a historical dir.
    if '--out-dir' not in sys.argv:
        sys.exit('effect_records: --out-dir is required (refusing to default to a historical prov directory)')
    lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    out = sys.argv[sys.argv.index('--out-dir') + 1]
    cap = int(sys.argv[sys.argv.index('--witness-cap') + 1]) if '--witness-cap' in sys.argv else 5000
    # M26: never overwrite existing outputs without --force (historical prov directories are immutable).
    existing = [n for n in ('effect_records_summary.json', 'effect_records_sample.jsonl', 'effect_witnesses.jsonl')
                if (Path(out) / n).exists()]
    if existing and '--force' not in sys.argv:
        sys.exit('effect_records: %s already holds %s; refusing to overwrite (pass --force to replace)' % (out, existing))
    run(lim, out_dir=out, witness_cap=cap)
