# SPDX-License-Identifier: GPL-2.0-or-later
"""X100T 1.11 stock menu node and cursor ABI, derived from firmware instructions (M27).

Independent host-only derivation, written to check upstream claims (a private upstream change, draft, head <private rev>)
and the facts our emulator harness already uses. No upstream code is reused: the derivation scans the hash-verified
image for instruction shapes, not for addresses, and every value comes from an instruction field.

  reset routine   movw/movt rB = cursor ; mov r0,rB ; mov r1,#0 ; movw r2,#SIZE ; bl memset
                  ldr r3,[pc,#k] (roots table - 4) ; add r1,r3,#SPAN ; ldr r2,[r3,#4]! ... ldr r2,[r2,#CHILD]
                  ... str{ne} r2,[rB,#SAVED]
  memset check    the callee splats r1 into a word and stores bytes (strb r1,[r0],#1) on its unaligned path
  getters         movw/movt r3 = cursor ; movw r2,#OFF ; ldr r0,[r3,r2]
  node size       bounded above by the closest spacing of distinct root nodes (they cannot overlap); the
                  children word at CHILD bounds it below by CHILD + 4

Static evidence only; it says nothing about a physical camera."""
import capstone
from capstone import arm as A

from . import stock_image

FIRMWARE = 'x100t-111'


class AbiError(ValueError):
    pass


class Image:
    def __init__(self, regions):
        self.regions = [(r.address, bytes(r.data), r.role) for r in regions]
        self.md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
        self.md.detail = True

    def word(self, address):
        for base, data, _ in self.regions:
            if base <= address and address + 4 <= base + len(data):
                return int.from_bytes(data[address - base:address - base + 4], 'little')
        return None

    def ins(self, address):
        w = self.word(address)
        if w is None:
            return None
        return next(self.md.disasm(w.to_bytes(4, 'little'), address), None)

    def movw_sites(self):
        """Addresses of A32 MOVW words followed by MOVT (encoding prefilter: bits 27-20 = 0x30 then 0x34)."""
        for base, data, role in self.regions:
            if role not in ('resident', 'resident-module', 'kernel'):
                continue
            for offset in range(0, len(data) - 7, 4):
                if data[offset + 3] & 0x0f == 0x03 and data[offset + 2] & 0xf0 == 0x00                         and data[offset + 7] & 0x0f == 0x03 and data[offset + 6] & 0xf0 == 0x40:
                    yield base + offset


def _imm(i, n):
    return i.operands[n].imm if len(i.operands) > n and i.operands[n].type == A.ARM_OP_IMM else None


def _reg(i, n):
    return i.operands[n].reg if len(i.operands) > n and i.operands[n].type == A.ARM_OP_REG else None


def _movw_movt(img, at):
    """(register, value) for movw rX,#lo ; movt rX,#hi at `at`, else None."""
    lo, hi = img.ins(at), img.ins(at + 4)
    if not lo or not hi or lo.mnemonic != 'movw' or hi.mnemonic != 'movt' or _reg(lo, 0) != _reg(hi, 0):
        return None
    return _reg(lo, 0), (_imm(hi, 1) << 16) | _imm(lo, 1)


def is_memset(img, entry):
    """The callee fills bytes with r1 (strb r1,[r0],#1 loop) and splats r1 for its word path."""
    body = [img.ins(entry + 4 * k) for k in range(20)]
    body = [i for i in body if i is not None]
    store_byte = any(i.mnemonic == 'strb' and _reg(i, 0) == A.ARM_REG_R1 and i.operands[1].mem.base == A.ARM_REG_R0
                     and getattr(i, 'writeback', False) for i in body)
    splat = sum(1 for i in body if i.mnemonic == 'orr' and A.ARM_REG_R1 in [o.reg for o in i.operands if o.type == A.ARM_OP_REG]) >= 2
    return store_byte and splat


def find_reset(img):
    """Every site shaped like the cursor reset routine; the derivation requires exactly one."""
    hits = []
    for at in img.movw_sites():
        mm = _movw_movt(img, at)
        if mm is None:
            continue
        rb, cursor = mm
        seq = [img.ins(at + 8 + 4 * k) for k in range(4)]
        if None in seq:
            continue
        mov0, mov1, size, call = seq
        if not (mov0.mnemonic == 'mov' and _reg(mov0, 0) == A.ARM_REG_R0 and _reg(mov0, 1) == rb
                and mov1.mnemonic == 'mov' and _reg(mov1, 0) == A.ARM_REG_R1 and _imm(mov1, 1) == 0
                and size.mnemonic == 'movw' and _reg(size, 0) == A.ARM_REG_R2 and call.mnemonic == 'bl'):
            continue
        loop = [img.ins(at + 24 + 4 * k) for k in range(12)]
        if None in loop or loop[0].mnemonic != 'ldr' or loop[0].operands[1].mem.base != A.ARM_REG_PC:
            continue
        if loop[1].mnemonic != 'add' or _imm(loop[1], 2) is None:
            continue
        if loop[2].mnemonic != 'ldr' or not getattr(loop[2], 'writeback', False) or loop[2].operands[1].mem.disp != 4:
            continue
        child = next((i for i in loop[3:8] if i.mnemonic == 'ldr' and _reg(i, 0) == _reg(i, 0)
                      and i.operands[1].mem.base == _reg(loop[2], 0) and i.operands[1].mem.disp), None)
        saved = next((i for i in loop[3:10] if i.mnemonic.startswith('str') and i.operands[1].mem.base == rb), None)
        if child is None or saved is None:
            continue
        literal = loop[0].address + 8 + loop[0].operands[1].mem.disp
        hits.append(dict(site=at, cursor=cursor, cursor_bytes=_imm(size, 1), memset=_imm(call, 0),
                         roots_minus_4=img.word(literal), roots_span=_imm(loop[1], 2),
                         child_offset=child.operands[1].mem.disp, saved_keys_offset=saved.operands[1].mem.disp,
                         child_site=child.address, size_site=size.address, span_site=loop[1].address))
    return hits


def find_getters(img, cursor):
    """Offsets read by movw/movt r = cursor ; movw r2,#off ; ldr r0,[r, r2]."""
    found = {}
    for at in img.movw_sites():
        mm = _movw_movt(img, at)
        if mm is None or mm[1] != cursor:
            continue
        off, load = img.ins(at + 8), img.ins(at + 12)
        if off and load and off.mnemonic == 'movw' and load.mnemonic == 'ldr':
            m = load.operands[1].mem
            if m.base == mm[0] and m.index == _reg(off, 0):
                found.setdefault(_imm(off, 1), []).append(at)
    return found


def derive(img=None):
    img = img or Image(stock_image.load(FIRMWARE).regions)
    hits = find_reset(img)
    if len(hits) != 1:
        raise AbiError('expected exactly one cursor reset routine, found %d' % len(hits))
    r = hits[0]
    if not is_memset(img, r['memset']):
        raise AbiError('reset callee %#x is not a byte-fill memset' % r['memset'])
    if r['roots_span'] % 4:
        raise AbiError('roots span is not whole words')
    roots_table = r['roots_minus_4'] + 4
    root_count = r['roots_span'] // 4
    roots = [img.word(roots_table + 4 * k) for k in range(root_count)]
    if None in roots:
        raise AbiError('roots table not mapped')
    if r['saved_keys_offset'] + 4 * root_count > r['cursor_bytes']:
        raise AbiError('saved keys run past the cleared cursor')
    getters = find_getters(img, r['cursor'])
    active = r['cursor_bytes'] - 4
    if active not in getters:
        raise AbiError('no getter reads the last cursor word')
    nodes = sorted(set(a for a in roots if a))
    spacing = min(b - a for a, b in zip(nodes, nodes[1:]))      # distinct nodes cannot overlap: size <= spacing
    return dict(cursor=r['cursor'], cursor_bytes=r['cursor_bytes'], root_count=root_count, roots_table=roots_table,
                empty_roots=[k for k, a in enumerate(roots) if not a], child_offset=r['child_offset'],
                saved_keys_offset=r['saved_keys_offset'], active_offset=active, getter_offsets=sorted(getters),
                node_size_upper_bound=spacing, reset_site=r['site'], size_site=r['size_site'], span_site=r['span_site'],
                child_site=r['child_site'], memset=r['memset'])


END_KEY = 0x7ffffffe          # children tables end with this key (located menu_tree descriptor, end_key)


def children_table_valid(img, node, offset, limit=64):
    """Does node+offset hold a pointer to (key, child-node) pairs that end with END_KEY within `limit` entries, every
    child either 0 or a mapped address? A structural test of a candidate children offset."""
    table = img.word(node + offset)
    if not table or img.word(table) is None:
        return False
    for k in range(limit):
        key, child = img.word(table + 8 * k), img.word(table + 8 * k + 4)
        if key is None or child is None:
            return False
        if key == END_KEY:
            return k > 0
        if child and img.word(child) is None:
            return False
    return False


def children_offset_census(img, roots_table, root_count, offsets=(0x18, 0x20)):
    """For each candidate offset, how many non-empty roots hold a structurally valid children table there."""
    roots = [img.word(roots_table + 4 * k) for k in range(root_count)]
    live = [a for a in roots if a]
    return {off: sum(children_table_valid(img, a, off) for a in live) for off in offsets}, len(live)
