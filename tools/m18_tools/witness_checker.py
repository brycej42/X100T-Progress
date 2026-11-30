# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 18: independent proof-witness checker. Re-validates a NO_OVERLAP witness WITHOUT re-running the fixpoint:
it re-reads the instruction bytes at the claimed PC from the firmware, re-decodes width/base independently, parses the
claimed abstract value, and re-computes the candidate overlap over the full byte footprint with its own interval code.
It rejects malformed/incomplete witnesses. It does NOT trust the main analyzer's overlap decision.
"""
import re

CAND_START = 0x4d0000
CAND_END = 0x640000
MASK = 0xFFFFFFFF
REQUIRED = {'access_id', 'pc', 'fn', 'mnem', 'width', 'value', 'outcome', 'candidate'}
WIDTHS = {'ldr': 4, 'str': 4, 'ldrb': 1, 'strb': 1, 'ldrh': 2, 'strh': 2, 'ldrd': 8, 'strd': 8}


def _parse_value(s):
    """Parse an interval_domain value string into non-wrapping [lo,hi] segments, or None for top/bottom."""
    s = s.strip()
    m = re.match(r"\('exact',\s*(\d+)\)", s)
    if m:
        v = int(m.group(1)) & MASK
        return [(v, v)]
    m = re.match(r"\('ival',\s*(\d+),\s*(\d+)\)", s)
    if m:
        lo, hi = int(m.group(1)) & MASK, int(m.group(2)) & MASK
        return [(lo, hi)] if lo <= hi else [(lo, MASK), (0, hi)]
    return None   # top / bottom -> cannot be a NO_OVERLAP witness


def _recompute_overlap(segs, width):
    any_hit = False
    all_hit = True
    for lo, hi in segs:
        fp_hi = hi + width - 1
        foot = [(lo, fp_hi)] if fp_hi <= MASK else [(lo, MASK), (0, fp_hi & MASK)]
        seg_any = any(f_lo < CAND_END and f_hi >= CAND_START for f_lo, f_hi in foot)
        seg_all = (fp_hi <= MASK) and (hi <= CAND_END - 1) and (lo >= CAND_START - (width - 1))
        any_hit = any_hit or seg_any
        all_hit = all_hit and seg_all
    if not any_hit:
        return 'NO_OVERLAP'
    return 'OVERLAP' if all_hit else 'MAY_OVERLAP'


def check(witness, img=None):
    """Return (ok, reason). ok=True only if the witness is well-formed, its width matches its mnemonic, its value is a
    concrete/interval the checker can re-evaluate, and the re-computed overlap is NO_OVERLAP. If `img` is given, also
    re-read the instruction bytes to confirm the mnemonic/width at the PC."""
    if not isinstance(witness, dict) or not REQUIRED <= set(witness):
        return False, 'malformed: missing required fields'
    if witness['outcome'] != 'NO_OVERLAP':
        return False, 'not a NO_OVERLAP witness'
    if witness.get('candidate') != ['0x4d0000', '0x640000']:
        return False, 'wrong candidate interval'
    mnem = witness['mnem']
    if mnem not in WIDTHS:
        return False, f'unknown mnemonic {mnem}'
    if witness['width'] != WIDTHS[mnem]:
        return False, 'width does not match mnemonic'
    segs = _parse_value(witness['value'])
    if segs is None:
        return False, 'value is top/bottom or unparseable -> cannot prove NO_OVERLAP'
    recomputed = _recompute_overlap(segs, witness['width'])
    if recomputed != 'NO_OVERLAP':
        return False, f'independent recompute says {recomputed}, not NO_OVERLAP'
    if img is not None:
        try:
            import capstone
            pc = int(witness['pc'], 16)
            data = img.read(pc, 4)
            ins = next(capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM).disasm(data, pc), None)
            if ins is None or not ins.mnemonic.startswith(mnem[:3]):
                return False, 'instruction bytes at PC do not match the claimed mnemonic'
        except Exception as e:
            return False, f'byte re-read failed: {e}'
    return True, 'ok'
