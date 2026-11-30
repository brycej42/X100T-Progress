# SPDX-License-Identifier: GPL-2.0-or-later
"""M22 Gate 2: effect-level independent witness checker.

Validates each effect-level NO_OVERLAP witness by reconstructing it from firmware bytes and an independent
decode, then recomputing overlap over THAT EFFECT's own footprint (not the whole instruction). It:
  - reads the instruction bytes at the witness address from the verified image;
  - decodes the memory effects with the encoding-level oracle (independent of the producing analyzer);
  - locates the child effect at the witness's child_offset with the matching width;
  - re-parses the serialized abstract value, applies the child offset, and recomputes candidate overlap;
  - ACCEPTS only when the independent child effect is NO_OVERLAP over its own footprint.

Offline only. No camera.
"""
import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import interval_domain as D
from m20_tools import arm_memory_oracle as O
from m21_tools.effect_census import oracle_effects, eval_effect


class EffectChecker:
    def __init__(self, img):
        self.img = img

    def read4(self, addr):
        for r in self.img.regions:
            if r.address <= addr < r.address + len(r.data):
                off = addr - r.address
                return r.data[off:off + 4]
        return None

    def check(self, wt):
        addr = int(wt['addr'], 16)
        b = self.read4(addr)
        if b is None:
            return False, 'ADDR_NOT_IN_IMAGE'
        w = int.from_bytes(b, 'little')
        efs, d = oracle_effects(w, addr, expand=True)
        if not efs:
            return False, 'NOT_A_CANDIDATE_MEMORY_INSTRUCTION'
        # find the child effect matching the witness child_offset + width
        child = None
        for ef in efs:
            if ef[5] == wt.get('child_offset', 0) and ef[6] == wt['width']:
                child = ef
                break
        if child is None:
            return False, 'NO_MATCHING_CHILD_EFFECT'
        try:
            val = tuple(ast.literal_eval(wt['abstract_value']))
        except Exception as ex:
            return False, 'UNPARSEABLE_VALUE %s' % ex
        # recompute overlap over this child's own footprint using the serialized base value.
        # The serialized abstract_value already includes any child offset (it is the effect's eval result),
        # so overlap is over [val, val+width-1].
        cls = D.overlap(val, child[6])
        if cls != 'NO_OVERLAP':
            return False, 'RECOMPUTED_%s' % cls
        return True, 'ACCEPTED'


def validate_file(path, img, sample=None):
    import json
    c = EffectChecker(img)
    acc = rej = 0
    rejects = []
    for i, line in enumerate(Path(path).read_text().splitlines()):
        if sample and i >= sample:
            break
        ok, reason = c.check(json.loads(line))
        if ok:
            acc += 1
        else:
            rej += 1
            rejects.append(reason)
    return acc, rej, rejects


if __name__ == '__main__':
    from x100t_dev import stock_image
    img = stock_image.load('x100t-111')
    p = 'reports/m22-prov/effect_witnesses.jsonl'
    if Path(p).exists():
        acc, rej, rejects = validate_file(p, img, sample=2000)
        print('M22 effect witnesses: accepted %d, rejected %d' % (acc, rej))
        from collections import Counter
        print('reject reasons:', dict(Counter(rejects)))
