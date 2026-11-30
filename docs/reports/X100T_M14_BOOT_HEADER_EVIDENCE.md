# X100T milestone 14: boot-header difference evidence

*FujiMod and the EXR II ROM research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Independent reproduction from the verified artifacts. Script `reports/m13_boot_static.py`; regression test `tests/test_m13_boot_static.py` (bytes/structure only). **No camera.**

## Reproduced facts (VERIFIED IN ORIGINAL X100T FIRMWARE / related ROM)

| Item | Value |
|---|---|
| X100T DAT | SHA-256 `8c84b29e…f3dd3d` (verified before parsing) |
| X70 DAT | SHA-256 `7dd5b358…` |
| Header derivation | native `0..0x200` + `0x800..0xa00` after `0xff`-inversion at DAT `0x25c` |
| X100T header | SHA-256 `f62d62b2…` |
| X70 header | SHA-256 `79859bdd…` |
| Differing words | **exactly one**: offset `+0x200` (file offset within the header) |
| X70 value | `0x04010001` |
| X100T value | `0x04040001` |
| Endianness | little-endian (big-endian interpretation differs; negative control passes) |

## Claim-by-claim confidence (the required separation)

| Claim | Status |
|---|---|
| **A.** The bytes differ at `+0x200` | **VERIFIED IN ORIGINAL X100T FIRMWARE** (reproduced locally, hash-checked) |
| **B.** The X70 ROM *reads* this field | **VERIFIED ON RELATED HARDWARE / ROM EVIDENCE** — the captured X70 EXR II ROM initializer streams the header's `+0x60…` array into DRAM-controller registers; `+0x200` lies in that array |
| **C.** The X70 ROM uses it for DRAM initialization | **VERIFIED ON RELATED HARDWARE / ROM EVIDENCE** (X70 ROM `0x80000304`), **INFERRED** for the exact `+0x200` word's role |
| **D.** The X100T ROM reads this field | **UNKNOWN** — no X100T ROM captured |
| **E.** The X100T ROM interprets it identically | **UNKNOWN** |
| **F.** The physical meaning of the bit difference | **UNKNOWN** |

## Semantic label, downgraded (as required)

The milestone-13 phrasing "DRAM-controller parameter" is **downgraded** to:

> "a boot-header word associated with DRAM initialization in the X70 ROM interpretation; X100T semantics unverified."

No local or public X100T consumer proves the field's meaning on the X100T, because there is no X100T ROM. The provenance of the "DRAM parameter" reading is the X70 ROM initializer only (`research/exr2-usb-boot.md`, `X100T_M13_BOOT_CHAIN.md`), which is related-hardware evidence.

## Regression test

`tests/test_m13_boot_static.py::test_rom_boot_header_differs_in_exactly_one_word` asserts **only** the bytes and structural location: exactly one differing word, at `+0x200`, with the two exact values, and the shared boot magic. It asserts **nothing** about DRAM semantics, so the test cannot drift into the unproven label. It passes.

## Why it still matters

Whatever the word means, X100T DRAM bring-up is **not byte-identical** to the X70. Any future assumption reusing X70 DRAM configuration for the X100T is therefore unsafe without X100T ROM evidence. The finding is a boundary marker, not a decoded parameter.
