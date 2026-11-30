# X100T milestone 29: handoff and M30 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (catalog, encoder data) and andywot (physical sessions, SD0, menu ABI, now on the private upstream repository main as `<private rev>`). Language-font bank by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused in M29: FujiMod's catalog and hide-films README were read for facts only.*

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M29_BASELINE_AND_UPSTREAM.md`
2. `X100T_M29_MEMORY_SAFETY.md`
3. `X100T_M29_FEATURES_AND_CONTROLS.md`
4. `X100T_M29_CORRECTION_LEDGER.md`
5. TEST_RESULTS.md (M29 section)

## Facts established in M29 (proven or observed)

- **Candidate narrowed.** [0x4D0000, 0x600000) is the candidate; [0x600000, 0x640000) is a stock-covered hazard, written by NAND **DMA** (two 0x20000 bus-master writes observed).
- **Language tables.** All 35 text rows write the bank and none writes the candidate. The font path loads nothing.
- **NAND reads.** 24 reader call sites: 5 exact (outside), 1 exact destination with unknown length (outside), 2 modeled, **16 run-time**.
- **Census.** The narrowed census is identical by class to the old one: 0 definite and 0 possible in the candidate. The interval switch is proven to work.
- **Stock-only emulator session** (English; boot, photo, playback, menus): 0 writes in the candidate.
- **Preservation trace.** 14.7 M calls into 28 previously unaudited callees showed 0 violations. Nothing is promoted.
- **hide-films EMULATOR_ONLY** for built-in and card films. 4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED.
- **Dial.** The firmware emits one event per half cycle; the emulator emits a full cycle per detent. Calibration is OFFLINE-REQUIRED.
- **Upstream.** The X100T menu ABI is on the private upstream repository main and matches our derivation.

## Hypotheses (not established)

- Physical detents are half-cycle.
- The 13 new candidate-valued MMIO writes are packed fields, not addresses.
- The `svc` handler's non-zero path is a non-returning fault path.

## M30 priorities (ranked by safety impact)

1. **Model the 16 run-time NAND reads** the way the language loader was modeled (tables and descriptors), and the font routine (`flashloader_overlay_action` `0x94e35c`).
2. **Classify the 13 new candidate-valued MMIO writes:** their writers (PCs via `--watch-writes`) and their register semantics.
3. **Write watches across more behavior:** language changes (find the SETUP > LANGUAGE path), movie, card reinsertion without the supply drop, bracketing. The memory watch is the instrument; it also records sources.
4. **Indirect-call targets** for the 40 callees, enabling a formal check, and the `svc #0` call-through targets.
5. **The 46 unresolved values** inside the retained candidate (address escape, global stores, unresolved control).
6. **Features (emulator only):** the HIDE FILMS page (lib/menu port, now that the menu ABI is upstream), recipe EXIF, and native half-cycle encoder support if evidence appears.

## Constraints (unchanged)

- No camera, USB, FF80 command, ROM or flash capture, SD media, DAT image or RAM payload.
- Jake's checkout is read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.
