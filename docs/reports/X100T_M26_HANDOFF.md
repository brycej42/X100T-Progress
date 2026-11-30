# X100T milestone 26: handoff and M27 plan

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Earlier firmware and imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles. FujiHack and fffw contributors credited per their repositories.*

2026-11-16. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M26_BASELINE_AND_UPSTREAM.md`
2. `X100T_M26_DECODER_AND_RECOUNT.md`
3. `X100T_M26_CANDIDATE_POINTER_PROOF.md`
4. `X100T_M26_RECIPE_EDITOR_INTEGRATION.md`
5. `X100T_M26_TRACKER_AND_ROADMAP.md`
6. `X100T_M26_MEMORY_SAFETY_AND_TESTS.md`, including the exit matrix

## What M26 established

**Decoder.** Oracle v2 fixes four defects in v1 (v1 itself is kept unchanged):

- the coprocessor over-count (21,130 + 1,258 non-memory sites removed);
- VFP offset addressing, which was unsound in v1;
- generic LDC/STC footprints;
- PC-based blocks.

**Transfer.** The shared M18–M25 transfer function was unsound in four ways:

- it ignored writeback;
- it left stale load destinations;
- it applied conditional writes unconditionally;
- it made an unstated AAPCS assumption.

`transfer_v2` fixes the first three and states the AAPCS assumption. The first recount was invalidated and a corrected one run. Every delta is attributed record by record.

**Corrected census.**

- 0 DEFINITE and 0 MAY in both populations; all four former MAY sites are now UNKNOWN and watchlisted.
- 5,233 earlier NO_OVERLAP sites are withdrawn.
- 1,028 analyzer-derived upgrades are held as PENDING_WITNESS.

**Candidate pointers.** 77 proven non-pointer, 83 unresolved, 0 dereferenced. Six soundness defects were found in the new explorer, and each fix only withdrew proofs. The `"A:\"` site (0x10BB480) is UNRESOLVED (address escape).

**Recipes.** Editor-written cards load, recall and apply in the emulator.

- Stock's DR/ISO menu rule refuses DR200/DR400 without a sufficient ISO. The mod rolls back to the stock slot exactly.
- The editor now warns about such recipes.

**Tracker.** 0 status changes. Three roadmap stubs.

**Corrections:**

- M25 effect-total arithmetic;
- M18–M25 NO_OVERLAP overstatement;
- the AAPCS misstatement;
- M26's own first pointer report.

## M27 priorities (ranked)

1. **Independent witness checker for the 1,028 PENDING_WITNESS sites**, and re-verification of the 84,147 + 26,925 NO_OVERLAP sites under v2. Re-derive each base interval from an independent per-function dataflow, sharing no code with `transfer_v2`, then compare.
2. **Abstract-interpretation coverage of the UNKNOWN mass.** 540,649 main and 531,757 boot/overlay sites are UNKNOWN. Rank them by distance-to-candidate and attack the closest functions first, for example with value-set analysis through globals.
3. **Pointer analysis for the 83 unresolved sites:**
   - mutable-global flow, with store-to-load matching for STORED_GLOBAL (65 sites);
   - indirect-call target sets (35);
   - a sound frame-restore rule that could recover the 12 FRAME_LOST withdrawals. It needs a stated frame-disjointness assumption and fixtures.
4. **DMA.** Enumerate DMA-capable engines and their descriptor sources on X100T 1.11. Until this is done, the candidate region cannot be shown free of device writes.
5. **AAPCS audit.** Mechanically check that callees preserve r4–r11 and sp, so that the assumption becomes a checked fact or is narrowed.
6. **Features (emulator only):**
   - recipe-exif: locate the EXIF writer;
   - hide-films;
   - the ISO ≥ 2500 shot path stops at the unmodeled register `0xfff30004`. Characterize it statically; do not stub it.

## Standing constraints (unchanged)

- No camera, USB, flashing, SD-boot card or boot ROM.
- No new DAT, ROM or flash images, and no RAM payloads.
- Jake's checkout is read only. No commit, push or fetch.
- Historical `m*-prov` and `records/m*-end` are immutable.
- No address-specific suppressions.
- Test counts come only from the runner.
