# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: cross-body function matcher (X100T_M71_FUNCTION_MATCHING.md). Read only.

    python reports/m71_tools/match.py OUT.json

Signature: the first N ARM words of a function with every immediate, branch offset and literal-pool word masked
(only the condition, opcode class and register fields are kept: mask 0xFFFFF000 for data processing / load-store,
0xFF000000 for B/BL, the whole word dropped for words that are not ARM data-processing / load-store / branch / block
transfer). A match is an exact masked-sequence hit at a 4-byte-aligned address of the other image. Positive controls:
every target searched in its own image must hit exactly once at its own address, and the X70 hit must carry the X70
ELF symbol that the X70 decomp gives the corresponding routine. Negative controls: the same signatures searched in
(1) the X70 resource data (resources2.bin), (2) 64 MiB of seeded random words and (3) the X100T image with each
signature's masked register fields permuted must not hit. Inputs: the verified X100T 1.11 stock image
(x100t_dev.stock_image) and the private upstream repository firmware/mapped/x70-110.elf (read only; symbols and loadable segments)."""
import json
import random
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402

X70 = Path('<PRIVATE_CHECKOUT>/firmware/mapped')
TARGETS = {
    0x97dff4: 'still-engine shadow -> MMIO descriptor copy',
    0x97e068: 'MMIO -> shadow descriptor copy (twin)',
    0x93b4cc: 'tone gain grid lookup (key -> 22 halfwords)',
    0x109bf18: 'two-key 7-bit per-field gain blend',
    0x93d93c: 'gain encoder (params -> 13-bit packed shadow)',
    0x93dc34: 'gain register group writer',
}
N = 12


def mask(w):
    op = (w >> 25) & 7
    if (w >> 28) == 0xF:
        return None
    if op in (0, 1, 2, 3):          # data processing, load/store immediate/register
        return w & 0xFFFFF000
    if op == 4:                      # block transfer: keep the register list
        return w
    if op == 5:                      # B/BL
        return w & 0xFF000000
    return None


def signature(words):
    return [mask(w) for w in words]


def hits(sig, words, base):
    first = next(i for i, m in enumerate(sig) if m is not None)
    out = []
    for i in range(len(words) - len(sig)):
        if mask(words[i + first]) != sig[first]:
            continue
        if all(m is None or mask(words[i + k]) == m for k, m in enumerate(sig)):
            out.append(base + 4 * i)
    return out


def x100t_words():
    img = stock_image.load('x100t-111')
    regions = []
    for r in img.regions:
        n = len(r.data) // 4
        regions.append((r.address, list(struct.unpack('<%dI' % n, r.data[:n * 4]))))
    return img, regions


def x70_image():
    from elftools.elf.elffile import ELFFile
    f = (X70 / 'x70-110.elf').open('rb')
    elf = ELFFile(f)
    regions = []
    for seg in elf.iter_segments():
        if seg['p_type'] == 'PT_LOAD' and seg['p_filesz']:
            d = seg.data()
            n = len(d) // 4
            regions.append((seg['p_vaddr'], list(struct.unpack('<%dI' % n, d[:n * 4]))))
    syms = {}
    st = elf.get_section_by_name('.symtab')
    if st:
        for s in st.iter_symbols():
            if s['st_value'] and s['st_info']['type'] in ('STT_FUNC', 'STT_NOTYPE'):
                syms.setdefault(s['st_value'] & ~1, s.name)
    return regions, syms


def search(sig, regions):
    out = []
    for base, words in regions:
        out += hits(sig, words, base)
    return out


def main(out):
    img, xt = x100t_words()
    x70, syms = x70_image()
    res = dict(n=N, targets=[])
    rng = random.Random(71)
    noise = [(0x10000000, [rng.getrandbits(32) for _ in range(1 << 24)])]
    data = Path(X70 / 'resources2.bin').read_bytes()
    res_words = [(0, list(struct.unpack('<%dI' % (len(data) // 4), data[:len(data) // 4 * 4])))]
    for t, what in TARGETS.items():
        sig = signature([img.u32(t + 4 * k) for k in range(N)])
        own = search(sig, xt)
        other = search(sig, x70)
        perm = [None if m is None else (m & ~0xF000) | (((m >> 12) + 1) & 15) << 12 for m in sig]
        row = dict(address=hex(t), what=what, own_hits=[hex(a) for a in own],
                   positive_self=own == [t],
                   x70_hits=[dict(address=hex(a), symbol=syms.get(a)) for a in other],
                   negative_resources=len(search(sig, res_words)),
                   negative_random=len(search(sig, noise)),
                   negative_permuted_in_x100t=len(search(perm, xt)))
        res['targets'].append(row)
        print(row)
    Path(out).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
