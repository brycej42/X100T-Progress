# X100T milestone 16: SD DMA alias model

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Rigorous provenance for the SD `| 0x40000000` transformation. Data `reports/m16-prov/sd-alias.json`. **Cortex-R4 has an MPU, not an MMU — no virtual translation is invented. No camera.**

## The question

M15 called bit 30 the "uncached alias". M16 tests that claim end-to-end rather than asserting it.

## Verdict fields

| Field | Verdict | Basis |
|---|---|---|
| SOFTWARE_TRANSFORMATION | **VERIFIED** | `orr r7,r7,#0x40000000` at `0x94cc24` in `storage_read_blocks` (X100T BINARY VERIFIED) |
| CPU_MEMORY_ATTRIBUTE | **VERIFIED** | loader MPU: region 0 `0x0`–`0x40000000` cacheable (`0x303`); region 1 `0x40000000`–`0x80000000` non-cacheable (`0x30c`). `A` is in region 0, `A\|0x40000000` in region 1 → **different attributes** |
| PHYSICAL_ALIAS_IDENTITY | **UNKNOWN / BLOCKED** | that `0x40000000+` physically aliases `0x0+` RAM is a SoC address-decode property, not in the Arm Cortex-R4 TRM and not provable from X100T main firmware |
| DMA_ADDRESS_MEANING | **UNKNOWN** | the controller-visible address domain is not established; the descriptor carries the transformed value, but its bus-address meaning needs SoC data |
| COHERENCY_MECHANISM | **INFERRED** | "non-cacheable alias" depends on both the non-cacheable attribute (VERIFIED) **and** physical aliasing (UNKNOWN) |
| PHYSICAL_COHERENCY | **BLOCKED** | no physical/SoC evidence |

## MPU attribute trace (D1, X100T BINARY VERIFIED)

| Region | Base | Size | Access | Type |
|---|---|---|---|---|
| 0 | `0x0` | 1 GiB | `0x303` | cacheable RW, XN-clear |
| 1 | `0x40000000` | 1 GiB | `0x30c` | **non-cacheable** RW alias |
| 2 | `0x80000000` | 2 GiB | `0x305` | other |
| 3 | `0xfff00000` | device | `0x30c` | device |
| 4 | `0xffff0000` | 64 KiB | `0x303` | high |

So `A` and `A | 0x40000000` **do** map to different MPU attributes (cacheable vs non-cacheable). What is **architectural** (the MPU attribute split, from the loader's own writes) is separated from what is **implementation-specific** (whether the two addresses reach the same RAM cells — the SoC decode).

## D2 — alias identity

No X100T evidence was found that proves `cached_address` and `cached_address | 0x40000000` reference the **same** RAM: no paired cached/uncached access of one buffer, no alias-mask helper, no physical-page calculation. The transformation is a **software convention** that *assumes* the SoC provides the alias. Absent SoC source, PHYSICAL_ALIAS_IDENTITY stays **INFERENCE/UNKNOWN**.

## D3 — DMA synchronization

Around the SD transfer, no explicit cache clean/invalidate of the buffer was found — consistent with reliance on a non-cacheable mapping. But per the milestone's rule, "cache maintenance not required" is asserted **only** on the memory-attribute premise, which itself rests on the unproven physical alias. So the coherency conclusion is **INFERRED**, not VERIFIED.

## D4 — CPU alias hazards

It was **not** established whether CPU code later reads the same storage through the cacheable alias (a mixed-attribute hazard). More importantly: **storage-DMA coherency does not imply instruction-cache safety.** Executing dynamically written code in the candidate remains a separate, unsolved problem (needs D-clean-to-PoU + I-invalidate + barriers, never exercised against a cache). This is flagged, not resolved.

## Controls (host-only; `tests/test_m16_controls.py`)

A `| 0x40000000` used as a non-address flag must **not** become alias proof; a descriptor that later masks the bit off, or carries the original pointer, must be distinguished; a 32-bit transform collision case is checked. The model does not promote the alias claim past INFERRED.

## Conclusion

The software bit-30 transform is VERIFIED and the MPU attribute split is VERIFIED, but **physical alias identity and physical coherency are UNKNOWN/BLOCKED**. "Uncached alias" is a well-supported **inference**, not an X100T physical fact.
