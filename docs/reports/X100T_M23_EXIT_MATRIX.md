# X100T milestone 23: Phase 0 exit matrix

*X100T research and development by Bryce Joles.* 2026-11-12. Every outstanding question as OFFLINE-CLOSED / OFFLINE-REMAINING / PHYSICAL-REQUIRED. No PASS for physical readiness. **No camera.**

## OFFLINE-CLOSED (answered by firmware/emulator analysis)
- Decoder completeness: 0 candidate-relevant memory forms missed by the oracle (M23 cross-check, 0 CAPSTONE_MEM_ONLY).
- Effect-level conservation: Σ(effect widths)==site footprint, 0 violations (M22/M23); VFP double stride verified.
- Candidate-range literals are not pointers: 0 of 94 loaded as a pointer (93 unaligned, 1 untargeted).
- Census reconciliation: 645,926 = 605,099 + 40,827; 605,099 = BOTH_MEMORY 598,682 + ORACLE_ONLY 6,417.
- 0 DEFINITE_OVERLAP at site and effect level; 3 MAY_OVERLAP preserved (no allow-list).
- FujiMod tracker captured from the live site (115 tasks); legacy-71 vs current-115 diff computed, both preserved.

## OFFLINE-REMAINING (further static/dynamic work, no hardware)
- Full-program mutable-global write-set fixpoint; allocator closure.
- Per-feature X100T qualification of the 3 EMULATOR_ONLY features to a documented level.
- Category-1/2 offline feature implementation (planned, not done).
- Updater commit/rollback offline trace with emulator failure injection.
- Parameterized interprocedural summaries / SCCs.
- Verbatim raw-HTML tracker scrape (current snapshot is faithful page-body extraction, not byte-verbatim).

## PHYSICAL-REQUIRED (needs X100T hardware or ROM)
- Boot-ROM entry points and DRAM init (no X100T ROM exists).
- Actual DMA-master ownership of the candidate; hardware descriptor behavior.
- Instruction/data cache coherency for code execution.
- Physical DRAM decode / alias identity.
- Wired interrupt / external-writer behavior.
- Any SD-boot, install, updater-on-camera, or FujiMod-on-camera step.

**Conclusion:** without new hardware evidence, physical deployment remains unsafe. **GO/NO-GO: NO-GO.**
