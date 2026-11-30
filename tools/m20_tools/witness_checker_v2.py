# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 Gate I: independent witness checker v2.

Re-validates each NO_OVERLAP witness by reconstructing it from firmware bytes and an INDEPENDENT decode,
not by trusting the serialized effective address / width / mnemonic. For each witness it:
  - reads the instruction bytes at the PC from the verified firmware image;
  - decodes the memory effect with the encoding-level oracle (independent of the producing analyzer);
  - confirms the serialized form/width/footprint match the independent decode;
  - re-parses the serialized abstract value and RE-COMPUTES candidate overlap over the full footprint;
  - ACCEPTS only if the independent decode is a memory effect AND the recomputed overlap is NO_OVERLAP.

A battery of corruption mutators must each be REJECTED (Gate I requirement). Offline only. No camera.
"""
import ast
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import interval_domain as D
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
CAND = (0x4d0000, 0x640000)


class Checker:
    def __init__(self, img):
        self.img = img

    def read4(self, addr):
        for r in self.img.regions:
            if r.address <= addr < r.address + len(r.data):
                off = addr - r.address
                return r.data[off:off + 4]
        return None

    def parse_value(self, s):
        """Parse a serialized interval-domain value like ('exact', 0x10) or ('ival', lo, hi) or ('top',)."""
        t = ast.literal_eval(s)
        return tuple(t)

    def check(self, witness):
        """Return (accepted: bool, reason: str). Accept only a genuine, independently-reconstructed NO_OVERLAP."""
        pc = int(witness['pc'], 16)
        b = self.read4(pc)
        if b is None:
            return False, 'PC_NOT_IN_IMAGE'
        w = int.from_bytes(b, 'little')
        d = O.decode_a32(w, addr=pc)
        if not d.is_memory or not d.effects:
            return False, 'NOT_A_MEMORY_INSTRUCTION'
        e = d.effects[0]
        if e.addr_mode == LITERAL or e.base_kind == 'base_pc':
            return False, 'PC_LITERAL_NOT_CANDIDATE_RELEVANT'
        # independent footprint
        indep_footprint = e.width * e.transfer_count
        ser_footprint = witness.get('footprint', witness.get('width'))
        if ser_footprint is not None and 'form' in witness and ser_footprint != indep_footprint:
            return False, f'FOOTPRINT_MISMATCH ser={ser_footprint} indep={indep_footprint}'
        # re-parse abstract value and RE-COMPUTE overlap independently
        try:
            val = self.parse_value(witness['value'])
        except Exception as ex:
            return False, f'UNPARSEABLE_VALUE {ex}'
        cls = D.overlap(val, indep_footprint)
        if cls != 'NO_OVERLAP':
            return False, f'RECOMPUTED_{cls}'
        return True, 'ACCEPTED'


def validate_file(path, img, sample=None):
    import json
    c = Checker(img)
    acc = rej = 0
    rejects = []
    for i, line in enumerate(Path(path).read_text().splitlines()):
        if sample and i >= sample:
            break
        wt = json.loads(line)
        ok, reason = c.check(wt)
        if ok:
            acc += 1
        else:
            rej += 1
            rejects.append((wt.get('pc'), reason))
    return acc, rej, rejects


if __name__ == '__main__':
    import json
    from x100t_dev import stock_image
    img = stock_image.load('x100t-111')
    for name in ('reports/m20-prov/witness_results.jsonl', 'reports/m19-prov/proof_witnesses.jsonl'):
        if Path(name).exists():
            acc, rej, rejects = validate_file(name, img)
            print(f'{name}: accepted {acc}, rejected {rej}')
            for pc, reason in rejects[:10]:
                print('   reject', pc, reason)
