# X100T milestone 32: stopped at Gate 2 (a previous claim is unsound)

*X100T research and development by Bryce Joles. Emulator and SoC catalog by Jake Teton-Landis (FujiMod, GPL-2.0, read only).*

**Status: resumed.** After this report, you told me to continue with F03 reclassified as UNKNOWN. The remaining gates are in `X100T_M32_MEMORY_SAFETY_AUDIT.md`, `X100T_M32_FEATURES_AND_TESTS.md` and `X100T_M32_HANDOFF.md`. The text below is the report as written at the stop.

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

The brief's stop conditions include "a previous claim is disproven" and "any proof logic is found unsound". Both happened in the first Gate 2 check. I stopped the automation, including two emulator sessions that were running. Evidence: `reports/m32-prov/stop_evidence.json`.

## Gate 0: passed

| Check | Result |
|---|---|
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e…60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; 20 modified, 0 untracked |
| Records | `m31-end` 354/354. Every older mismatch is a living doc or a tool with a documented later change |
| Processes | none of ours; one unrelated app runtime (another desktop application) |
| Frozen regression | **1,824 passed, 0 failed, 0 skipped, exit 0, 310.05 s** (01:02:32 → 01:07:44 −06:00). 1,698 input files hashed before and after: **0 differences**. Records are in `reports/m32-prov/baseline/` (log, times, environment, both snapshots) |

**Provenance gap found in Gate 0.** `reports/m21_tools/effect_census.py` was changed in M22 (the VFP-double stride fix, documented in `X100T_M22_EFFECT_CENSUS.md:27`). No end record has hashed it since, because `m22-end` left it out. It is explained, not drift, and the next record must hash every tool.

## The stop: flash ledger F03 and F10

I re-derived each of the 24 sites' destination register (r2; r1 holds the blocks) with the strict M27 stepper, independently of the ledger's hand-entered table. 22 sites agree. Two do not:

| Site | M31 claim | What the instructions show | M32 status |
|---|---|---|---|
| F03 `0x94d3cc` | EXACT `0x449c4000` | r4 = 0x449c4000 is built at 0x94d39c and must survive `bl 0x951ffc` and `bl 0x42190` before `mov r2, r4`. Both callees **fail** the callee-save audit (indirect `blx r3` at 0x9c52b4 and 0x415a0) | **UNKNOWN**: true only under AAPCS, which this project never promotes |
| F10 `0x94decc` | EXACT `0xc6c0e0` | `0x94deb8` (`movt r4, #0xc6`) is a branch target (`bge` at 0x1ea3404), so the low half can come from elsewhere | **BOUNDED_OUTSIDE**: within [0xc60000, 0xc90000) |

**The unsound check.** `test_exact_sites_are_in_the_instructions` (M31) checked only that a movw/movt pair with the value appears within 0x40 bytes. It did not check that the value reaches r2 at the call. It passed on both sites.

**Effect on the count.** The ledger's own record stays as written (records are immutable). In strict terms it now reads **0 OVERLAP_RETAINED, 12 UNKNOWN** (11 + F03), 6 EXACT, 1 BOUNDED_OUTSIDE (F10), 1 wrapper, 1 disabled table, and 3 table banks: 24 in all. No address inside the candidate was found.

## Partial scenario evidence (collected before the stop)

These are stock-only boots with no mod in RAM. The watch covered [0x4CF000, 0x641000): the whole candidate, one page on each side, and the bank.

| Stage | Candidate writes | Other |
|---|---|---|
| Boot (2 sessions) | **0** | bank control: device writes at 0x600000 and 0x620000 (0x20000 each) |
| Menu walk (40 rows) | **0** | — |
| Movie | — | **refused** again: "warp geometry exceeds packed422 endpoint law" (NOT-EXERCISED) |

**New finding at the edges.** At boot, two 0x20000-byte device (DMA) writes are adjacent to the candidate:

- **[0x4B0000, 0x4D0000)** ends exactly at the candidate's lower edge;
- **[0x640000, 0x660000)** starts exactly at the bank's upper edge.

Neither address is a fixed destination in the ledger, so they probably come from a run-time flash site. Neither is inside the candidate. There is **no margin**, though: one more block from the lower loader would land at 0x4D0000.

The 15 candidate-valued register pairs recur unchanged during the movie attempt.

## Corrections to the M32 brief

1. **Host tier.** The host tier is 727 tests (M31 final), not 418.
2. **Candidate size.** [0x4D0000, 0x600000) is 1,245,184 bytes. The bank [0x600000, 0x640000) lies above it; it is not its "upper half".
3. **Hide films.** The page exists as a host model plus the emulator mod, not as an on-camera menu. It has been EMULATOR_ONLY since before M30, so there is nothing to "move".
4. **Idempotent tagging.** "Tagging twice yields an identical JPEG" already holds: the second call returns the input unchanged.

## Not done (stopped)

- **Gates 1 and 4:** the main session's photo, playback, bracketing, language change and restore, wireless page, WLAN key and eject stages. Also the patched-language positive control (tool ready in `reports/m32_tools/scenarios_full.py`) and the mod-run CPU-store positive control.
- **Gates 3, 5, 6, 7 and 8** in full.

Nothing was written to Jake's checkout, FujiMod or any record. There was no camera, USB or SD use.
