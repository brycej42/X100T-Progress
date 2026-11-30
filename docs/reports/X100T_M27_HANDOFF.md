# X100T milestone 27: handoff and M28 plan

*FujiMod, the private upstream repository and the EXR II emulator by Jake Teton-Landis. New X100T upstream work by itsties (emulator bring-up, catalog) and andywot (first physical X100T sessions, menu ABI, AF and locator fixes). Language-font bank by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles.*

2026-11-18. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M27_UPSTREAM_RECONCILIATION.md`: 12 PRs audited, file- and feature-level comparison.
2. `X100T_M27_MENU_ABI_AND_COMPATIBILITY.md`: the compatibility experiment and the recipe acceptance runs.
3. `X100T_M27_MEMORY_SAFETY_AND_WITNESS.md`: the independent checker, the block-direction defect, and hazard additions.
4. `reports/m27-prov/fujimod_tracker_m27.json`: 0 status changes and the revised roadmap.

## Starting state, verified

- **Firmware hash** verified.
- **Jake's checkout:**
  - HEAD `<private rev>`, status identical to `m26-end`, 0 untracked files.
  - Local `origin/main` is now `<private rev>`, which equals public main; moved without our action.
- **M26 suite:** 1,606 passed, exit 0, 276.78 s (`reports/pytest-m27-baseline.log`).
- **`records/m26-end`:** all 383 hashes verify.
  - Its `sources.sha256` has CRLF line endings (written by Python text mode on Windows), so check it with `tr -d '\r' < sources.sha256 | sha256sum -c -`.
  - The M26 record is left unchanged. The M27 record is written with LF.

## What M27 established

**Upstream.** All 10 X100T-related PRs from 11-17 and 11-18 are open; a private upstream change and a private upstream change are drafts. a private upstream change and a private upstream change, from earlier, are merged.

- Upstream brought up strict boot, SD boot v1/v2 emulation, update emulation, a full control catalog, ND/EVF/eye-sensor models and browser support. **None of it is merged.**
- There are **no X100T FujiMod features upstream**, so our film, recipe and effects stack has no counterpart.
- One owner's physical sessions (a private upstream change) are recorded as external observations only.

**Menu ABI.** a private upstream change's claims are verified independently from instructions and at run time. Our existing 44-byte node work agrees with them.

**Recipes.** Fresh M27 boots reproduce M26 exactly:

- C7 recall;
- ISO/DR acceptance;
- refusal with rollback to the stock slot.

The ISO ≥ 2500 shot stop remains unresolved.

**Memory.**

- The independent checker promotes **0** of the 1,028 held sites under strict rules.
- It corroborates 301 under AAPCS and finds no overlap.
- **New soundness defect:** oracle v1/v2 ignored the block-transfer direction for general-register LDM/STM. Fixed in oracle v3. A controlled run shows it changes **0** X100T census classes.

## M27 plan rewrite: what changed and why

The pre-upstream M27 plan (in `X100T_M26_HANDOFF.md`) was:

1. independent witness checker;
2. UNKNOWN reduction;
3. 83 unresolved pointers;
4. DMA;
5. AAPCS audit;
6. features.

| Pre-upstream item | In M27 | Reason |
|---|---|---|
| 1 Independent witness checker | **Done.** 0 promotions; it found the block-direction defect. | — |
| 2 UNKNOWN reduction | Not started | — |
| 3 Unresolved pointers | Not started | — |
| 4 DMA | Still open | Now includes upstream's SD0 host at `0xfff50000` (a private upstream change) |
| 5 AAPCS audit | **Moved up** | Every one of the 301 corroborated sites hinges on it |
| 6 Features | **Re-prioritized** | The menu ABI is verified, which makes hide-films the cheapest next feature; upstream's catalog corroborates our command dial |

## M28 priorities (ranked)

1. **AAPCS audit.** Mechanically check that callees preserve r4–r11 and sp across the call graph. If it holds for the callees involved, up to 301 held sites could be promoted through the strict checker extended with checked callee summaries.
2. **DMA-master inventory.** NAND `0xfff52000`; SD `0xfff44000`, `0xfff48000` and **`0xfff50000` (new, a private upstream change)**; imaging; USB. Locate descriptor sources statically.
3. **Re-run the v1 baselines with oracle v3** only if a historical comparison needs them. They are optional, since v2 shows 0 class changes.
4. **hide-films (emulator only).** Use `menu_abi.derive()` and `film_menu` to filter picker and Q rows, with tests per surface.
5. **Command-dial direction.** Locate it in the firmware, then use upstream #378's control IDs as test data.
6. **Unresolved candidate pointers (83):** global store-to-load matching, indirect-call targets, a sound frame-restore rule.
7. **Upstream tracking.** After #378/#379/#989/#990 merge: decide whether to port ND/EVF/eye sensor into our local fork. That needs a test-contract comparison first; the two emulator architectures differ.
8. **recipe-exif.** Locate the stock EXIF writer.

## Standing constraints (unchanged)

- No camera, USB, FF80 command, ROM or flash capture, SD media, DAT image or RAM payload.
- Jake's checkout is read only. No commit, push, fetch or merge.
- the private upstream repository is private and unlicensed: never redistribute its content.
- FujiMod is GPL-2.0: keep attribution for anything adapted. Nothing was adapted in M27; only facts were compared.
- Historical records are immutable. Test counts come only from the runner.
