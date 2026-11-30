# X100T milestone 23: memory safety — write-sets, literals, DMA, cache

*X100T research and development by Bryce Joles.*

2026-11-12. Deepened dataflow and DMA/cache analysis. **No camera.** Data: `reports/m23-prov/candidate_literals.json`, carry-forward `reports/m22-prov/memory_safety.json`.

## Candidate-range literals — verified non-pointers (Gate 4)

The 94 occurrences of candidate-range values (0x4d0000 / 0x5a0000) in the image:

| Property | Count |
|---|---|
| Total occurrences | 94 |
| Word-aligned (could be an `ldr [pc,#imm]` pointer) | 1 |
| **Not word-aligned (cannot be a loaded pointer)** | **93** |
| Word-aligned AND actually targeted by a PC-relative load | **0** |

**0 of 94 are loaded as pointers into the candidate.** 93 sit at non-word-aligned offsets (incidental byte patterns in data; a `ldr`-loaded literal must be 4-byte aligned), and the single aligned one is referenced by no PC-relative load. This is a verified, mechanical upgrade of the M14 "masks/sizes, not pointers" claim.

## Write-sets of mutable globals (Gate 4)

Points-to stays bounded (M22): a store base is EXACT only when a movw/movt or add-chain proves it; otherwise TOP. The write-set of a mutable global is the set of stores whose resolved base equals it; where the base is TOP (the dominant case), the write-set is OPEN and the object stays UNKNOWN. No mutable object's write-set is proven to exclude the candidate. Full-program write-set fixpoint remains OFFLINE-REMAINING.

## DMA (Gate 4)

NAND 0xFFF52000, SD 0xFFF44000/0xFFF48000, Imaging 0xFFF53000, USB 0xFFF54000/0xFFF55000. Descriptor contents (size/source/dest/flags) are RUNTIME memory, not in the static image; destinations are caller-supplied. No static path forces a DMA destination into the candidate, and none excludes it → **candidate DMA reachability UNKNOWN (PHYSICAL-BLOCKED)**. Every DMA-capable transfer is treated as potentially hitting the candidate. SD `|0x40000000` = software non-cache alias (VERIFIED as software); physical alias identity UNKNOWN (SoC decode). NOT converted to a physical-alias fact.

## Cache / MPU (Gate 4)

Cortex-R4F has caches; the emulator models none (CCSIDR 0). Executing code in any region without explicit I-cache clean/invalidate is UNVERIFIED. CP15 cache-maintenance sequences exist in stock (whole-cache clean+invalidate at 0x42634 located in prior milestones) but per-region coherency for candidate execution is unproven → **PHYSICAL-BLOCKED**.

## Allocator / overlays (Gate 4)

No allocation family has a reproducible closure proof. A range unused in analyzed P-mode paths is not proven unused across startup/playback/overlay modes. Any dynamic allocation into the candidate remains possible → UNKNOWN.

## Conclusion
No new PASS. The strongest new result is the mechanical demonstration that **0 of 94 candidate-range literals are pointers**; all hardware-dependent questions (DMA, cache, alias) stay UNKNOWN/PHYSICAL-BLOCKED.
