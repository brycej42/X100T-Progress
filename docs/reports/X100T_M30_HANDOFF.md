# X100T milestone 30: handoff and M31 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties and andywot. Language-font bank by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused in M30.*

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M30_BASELINE.md`
2. `X100T_M30_MEMORY_SAFETY.md`
3. `X100T_M30_FUJIMOD_FEATURES.md`
4. TEST_RESULTS.md (M30 section)
5. `X100T_M29_CORRECTION_LEDGER.md` (still the ledger; M30 additions below)

## Verified in M30

**Flash→RAM reads.** 59 rows over the 24 reader sites:

- **0 reach the candidate.**
- 35 hit the language-bank hazard.
- The font loader stays within [0x6e0000, 0x840000).
- 14 are UNKNOWN.

**Candidate-valued register writes.** 15 pairs, with writers identified:

| Formation | Pairs |
|---|---|
| Field-composed from zero (geometry) | 3 |
| Field inserted | 1 |
| Run-time copy | 1 |
| Table upload | 10 |

All 15 stay UNKNOWN.

**Scenarios.** Stock-only boot, photo, playback and bracketing wrote **0** bytes to the candidate. Movie was refused by the emulator. Eject, language and Wi-Fi were not exercised.

**The 83 values.** 46 are in the candidate and 37 in the bank. Of the 46: 0 dereferenced; `0x1da5478` is newly PROVEN_NON_POINTER_EXPLORED; 44 UNKNOWN; 0x10BB480 is UNSAFE_ESCAPE.

**ABI.** 0 promotions. The negative control (an indirect call to a clobbering callee) is caught.

**Features:**

- the HIDE FILMS page model works end to end in the emulator;
- the recipe-EXIF host transform is tested on real emulator JPEGs;
- an editor bug that erased the hidden set was fixed;
- tracker unchanged: 4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED.

## Corrections added in M30 (to the M29 ledger)

| # | Earlier | Correction |
|---|---|---|
| 16 | M25–M29 recipe editor: `CardLayout.save` rewrote SETTINGS.JSN as recipes only | It now keeps other sections; previously it would erase `films.hidden` |
| 17 | M30 brief: table "at flash 0xAECFB0" | Firmware-image table at `0xaecfb8`; the flash offsets are row fields |
| 18 | M30 development: argument-destination functions with no direct caller | They were dropped silently; now UNKNOWN rows (5) |

## M31 priorities (ranked by safety impact)

1. **The 14 UNKNOWN NAND reads.** Trace the run-time objects (`0x920974` returns), the 5 indirectly reached functions (find function-pointer tables) and the 6 unknown callers.
2. **The 15 register writes.** Identify each block's register map, in particular whether `0xfff4303c` (decompressor) or the table-uploaded `0xfff45xxx` and `0xfff44xxx` registers are DMA addresses. Use the emulator models' register semantics in FujiMod's crates (read only).
3. **Movie mode.** The refusal ("warp geometry … packed422") is an emulator modeling gap. Characterize it statically before any model change, then watch the candidate. Also add a language-change path (SETUP > LANGUAGE via the verified menu ABI) and card eject without the supply drop.
4. **The 44 UNKNOWN values** in the candidate: global store-to-load matching beyond exact readers, and indirect-call targets.
5. **ABI:** indirect-call target sets for the 40 callees, `svc #0` call-through targets, and the 23 callees never exercised.
6. **Features (emulator only):** the on-camera HIDE FILMS page through a lib/menu port (the menu ABI is upstream); recipe-EXIF in camera, after locating stock's EXIF writer.

## Constraints (unchanged)

- No camera, USB, FF80 command, ROM or flash capture, SD media, DAT image or RAM payload.
- Jake's checkout is read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.
