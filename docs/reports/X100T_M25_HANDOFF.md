# X100T milestone 25: handoff and M26 plan

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Earlier firmware and imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles. FujiHack and fffw contributors credited per their repositories.*

2026-11-16. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M25_BASELINE_AND_INTEGRITY.md`: verified start state and the M23 incident repair.
2. `X100T_M25_GITHUB_UPSTREAM_AUDIT.md`: upstream findings.
3. `X100T_M25_DECODER_DISAGREEMENT_AUDIT.md` and `X100T_M25_CANDIDATE_POINTER_PROOF.md`: corrected M24 claims.
4. `X100T_M25_MEMORY_EFFECT_INTEGRITY.md`: census preserved; boot and overlays added.
5. `X100T_M25_FUJIMOD_FEATURE_TRACKER.md` and `X100T_M25_EMULATOR_FEATURE_IMPLEMENTATION.md`.
6. `X100T_M25_TEST_AND_SAFETY_REPORT.md`.

## Verified (mechanically, this milestone)

- Firmware hash and size; Jake's checkout unchanged; M24 baseline reproduced: 1,446 passed.
- M22 provenance restored byte-exactly; the census is deterministic.
- All 11 upstream fujimod X100T unit hashes match our decoded image.
- ORACLE_ONLY: 3,742 register-only (oracle over-count), 2,358 PC-based block transfers with exact footprints (none hits the candidate), 329 in upstream data units, 2,346 unresolved.
- Census 645,926 / 4,966,142 unchanged and conserving.
- Boot and overlay census: 559,940 sites, 0 definite, 1 MAY_OVERLAP.
- Candidate-range constructions: 160 total, 0 dereferenced, 56 proven non-pointer intraprocedurally, 104 unresolved.
- Recipe editor output is accepted by the real parser; 15 invalid edits are refused by both.
- Final regression: **1,516 passed, 0 failed, 0 skipped**.

## Corrected claims

- M24 "ORACLE_ONLY is data-as-code (92% non-AL)": withdrawn.
- M24 "no candidate pointer is formed": not supported; replaced by the bounded statements in the pointer-proof report.
- M24 site values 0x55FFFF and 0x609B07: actually 0x550001 and 0x600001.
- M24 "0x10BB480 overwritten before dereference": wrong (a 1-byte overwrite and an escaping slot address).
- M22 "2,000 witnesses": the file held 2,500; 2,000 were checked.
- M19–M24 census scope: it omitted boot and overlay code. That is now analysed as a separate population.

## Hypotheses (not established)

- 0x5C3A41 is the path string `"A:\"`.
- The 0x55xxxx / 0x60xxxx constants are message IDs and switch bitmasks.
- 0x1D0E158 is literal-pool data.
- Upstream's network heap (0x1E000000) is unused on an X100T without Wi-Fi activity.

## Unresolved

All Gate 7 hazards; the 104 escapes; 4 MAY_OVERLAP; 4,877,595 + 1,613,927 UNKNOWN effects; X100T boot ROM; DMA and cache behaviour on hardware.

## Ranked M26 plan

1. **Recipe workflow, end to end in the emulator.** Load editor-written recipes into C1–C7 through the existing recorded or fresh run harness, recall them, and compare rendered JPEGs with the existing per-setting expectations. This is the highest user value and turns a host tool into demonstrated emulator behaviour.
2. **Oracle v2 + CFG v2 + one controlled recount.** Architectural coprocessor op1 decode, so the 21,130 over-counted sites leave as non-memory; exact PC-based block footprints; no fall-through after unconditional returns; PC-load targets treated as data. Publish a record-level delta. MAY or UNKNOWN may only stay or move to UNKNOWN.
3. **Static study of upstream's X100T execution model.** The `exr2_query_heap` allocation routines, code alias 0x40000000, the located cache routines (0x42624…), and whether the 0x1E000000 network heap has firmware writers. Use fujimod's facts as inputs (GPL-2.0, read-only, attributed); adopt nothing as safe.
4. **Offline features**, ranked: `recipe-exif`, `hide-films`, `menu-order`, `date-folders` / `sd-volume-name`. Each needs its own emulator tests.
5. **Interprocedural follow-up of the 104 escapes.** Callee summaries for the most frequent call targets, so constructions like the `"A:\"` string can be proven or kept UNKNOWN on evidence.
6. **Watch upstream.** X-E2S (same EXR II generation) has camera-side progress. Its method may inform future physical prerequisites but is not X100T evidence.

## Integrity at close

`records/m25-end/` holds the firmware hash, the source and artifact hashes, Jake's state, status and submodules, and tool versions. No hardware or repository boundary was crossed.
