# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 17: a sound 32-bit abstract value domain for effective-address analysis.

A value is one of:
  ('exact', v)                     single 32-bit value
  ('ival', lo, hi)                 modular interval; lo<=hi is [lo,hi]; lo>hi WRAPS = [lo,2^32)+[0,hi]
  ('top',)                         unknown (any 32-bit value)
  ('bottom',)                      infeasible (proven unreachable)

Arithmetic obeys 32-bit ARM wrap semantics. Transfer functions never silently clamp; when a result cannot be soundly
bounded they widen to top. Candidate overlap is computed over the FULL byte footprint [base, base+width-1] against the
canonical half-open interval [start_inclusive, end_exclusive).
"""
MASK = 0xFFFFFFFF
CAND_START = 0x004D0000   # inclusive
CAND_END = 0x00640000     # exclusive

TOP = ('top',)
BOTTOM = ('bottom',)


def exact(v):
    return ('exact', v & MASK)


def ival(lo, hi):
    lo &= MASK
    hi &= MASK
    return ('exact', lo) if lo == hi else ('ival', lo, hi)


def is_top(v):
    return v[0] == 'top'


def is_bottom(v):
    return v[0] == 'bottom'


def _segments(v):
    """Non-wrapping [lo,hi] segments covered by v (inclusive). None for top; [] for bottom."""
    if v[0] == 'exact':
        return [(v[1], v[1])]
    if v[0] == 'ival':
        lo, hi = v[1], v[2]
        return [(lo, hi)] if lo <= hi else [(lo, MASK), (0, hi)]
    if v[0] == 'bottom':
        return []
    return None  # top


def width_span(v):
    """Approximate number of values covered (for widening decisions); MASK+1 for top."""
    segs = _segments(v)
    if segs is None:
        return MASK + 1
    return sum(hi - lo + 1 for lo, hi in segs)


# ---- transfer functions (32-bit modular) ----

def add(a, b):
    if is_bottom(a) or is_bottom(b):
        return BOTTOM
    if is_top(a) or is_top(b):
        return TOP
    sa, sb = _segments(a), _segments(b)
    # sound only when the total span fits without wrapping ambiguity across all segment pairs
    results = []
    for (la, ha) in sa:
        for (lb, hb) in sb:
            lo = (la + lb) & MASK
            hi = (ha + hb) & MASK
            if (ha - la) + (hb - lb) > MASK:        # span too wide to bound
                return TOP
            if (la + lb) <= MASK and (ha + hb) > MASK:  # the sum wraps -> split represented as wrapping ival
                results.append(('ival', lo, hi))
            else:
                results.append(ival(lo, hi))
    return join_list(results)


def sub(a, b):
    if is_bottom(a) or is_bottom(b):
        return BOTTOM
    if is_top(a) or is_top(b):
        return TOP
    return add(a, neg(b))


def neg(a):
    if is_bottom(a):
        return BOTTOM
    if is_top(a):
        return TOP
    segs = _segments(a)
    out = []
    for lo, hi in segs:
        out.append(ival((-hi) & MASK, (-lo) & MASK))
    return join_list(out)


def and_(a, b):
    # AND with a constant mask gives a sound upper bound [0, mask] when the other side is unknown.
    if is_bottom(a) or is_bottom(b):
        return BOTTOM
    if a[0] == 'exact' and not is_bottom(b):
        return _and_mask(b, a[1])
    if b[0] == 'exact' and not is_bottom(a):
        return _and_mask(a, b[1])
    return TOP


def _and_mask(v, mask):
    mask &= MASK
    if v[0] == 'exact':
        return exact(v[1] & mask)
    # result is within [0, mask]; a contiguous low mask (2^n-1) bounds the value to [0, mask]
    if (mask & (mask + 1)) == 0:
        return ival(0, mask)
    return ival(0, mask)  # still a sound superset


def lsl(a, n):
    if is_bottom(a):
        return BOTTOM
    if is_top(a) or n < 0 or n > 31:
        return TOP
    segs = _segments(a)
    out = []
    for lo, hi in segs:
        if ((hi << n) & ~MASK):   # shifting out of 32 bits -> cannot bound soundly
            return TOP
        out.append(ival((lo << n) & MASK, (hi << n) & MASK))
    return join_list(out)


def orr(a, b):
    if is_bottom(a) or is_bottom(b):
        return BOTTOM
    if a[0] == 'exact' and b[0] == 'exact':
        return exact(a[1] | b[1])
    return TOP


def movt(cur, imm16):
    """MOVT: set bits [31:16] to imm16, keep [15:0]."""
    if cur[0] == 'exact':
        return exact((cur[1] & 0xffff) | (imm16 & 0xffff) << 16)
    return TOP


# ---- lattice ----

def join(a, b):
    if is_bottom(a):
        return b
    if is_bottom(b):
        return a
    if is_top(a) or is_top(b):
        return TOP
    lo = min(s[0] for s in _segments(a) + _segments(b))
    hi = max(s[1] for s in _segments(a) + _segments(b))
    # conservative hull (non-wrapping); if either wrapped, widen
    if any(s[0] == 'ival' for s in ([a, b])) and (a[0] == 'ival' and a[1] > a[2] or b[0] == 'ival' and b[1] > b[2]):
        return TOP
    return ival(lo, hi)


def join_list(vals):
    out = BOTTOM
    for v in vals:
        out = join(out, v)
    return out


def widen(old, new):
    """Widening: if the interval grew, jump to top (sound, guarantees termination)."""
    if is_bottom(old):
        return new
    if is_top(old) or is_top(new):
        return TOP
    if width_span(new) > width_span(old):
        return TOP
    return join(old, new)


# ---- candidate overlap over the full byte footprint ----

def overlap(v, width):
    """Classify the access footprint [base, base+width-1] for base in v against [CAND_START, CAND_END).
    'OVERLAP' = every base's footprint intersects the candidate; 'NO_OVERLAP' = none does; 'MAY_OVERLAP' = some do;
    'UNKNOWN' = top; 'IMPOSSIBLE' = bottom. A base's footprint intersects iff base <= CAND_END-1 and
    base+width-1 >= CAND_START (with footprint wrap handled)."""
    assert width >= 1
    if is_bottom(v):
        return 'IMPOSSIBLE'
    if is_top(v):
        return 'UNKNOWN'
    segs = _segments(v)
    any_hit = False
    all_hit = True
    for lo, hi in segs:
        # footprint byte-range of the whole base segment: [lo, hi+width-1], split on wrap
        fp_hi = hi + width - 1
        foot = [(lo, fp_hi)] if fp_hi <= MASK else [(lo, MASK), (0, fp_hi & MASK)]
        seg_any = any(f_lo < CAND_END and f_hi >= CAND_START for f_lo, f_hi in foot)
        # every base in [lo,hi] intersects iff hi <= CAND_END-1 and lo >= CAND_START-(width-1), no wrap
        seg_all = (fp_hi <= MASK) and (hi <= CAND_END - 1) and (lo >= CAND_START - (width - 1))
        any_hit = any_hit or seg_any
        all_hit = all_hit and seg_all
    if not any_hit:
        return 'NO_OVERLAP'
    return 'OVERLAP' if all_hit else 'MAY_OVERLAP'
