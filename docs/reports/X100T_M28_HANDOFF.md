# X100T milestone 28: handoff and M29 plan

*FujiMod, the private upstream repository and the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (catalog, encoder data) and andywot (first physical sessions, SD0, menu ABI). Language-font bank by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles.*

2026-11-18. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M28_BASELINE.md`: baseline, plus corrections to the brief's audit summary.
2. `X100T_M28_DMA_INVENTORY.md`: **the stock language bank in [0x600000, 0x640000)**; SD0; the MMIO census.
3. `X100T_M28_MEMORY_PROOF.md`: the 1,028 held sites and the callee-save audit.
4. `X100T_M28_CANDIDATE_ANALYSIS.md`: the 83 unresolved values.
5. `X100T_M28_FEATURE_HIDEFILM.md`: hide-films (card films).
6. `X100T_M28_DIAL_DIRECTION.md`: the command-dial decoder.
7. `X100T_M28_TEST_SAFETY.md`: regression and safety case.

## What M28 established

**1. Stock writer in the candidate.**

- A language text bank is loaded from NAND to [0x600000, 0x640000). Evidence: a static table of 35 rows plus a pure-stock emulator boot.
- The stated candidate [0x4D0000, 0x640000) is **not free** in its top 256 KiB. The static census reported 0 definite and 0 possible overlaps there, because the destination comes from a table at run time.
- What remains, [0x4D0000, 0x600000), is unproven.

**2. SD host correction.** The SD card host is SDHCI at `0xfff50000`, built with `mvn`, which explains why M15's movw/movt scan missed it. The M15/M16 "SD host" `0xfff44000`/`0xfff48000` are still-processor and image-combination blocks.

**3. Held sites.**

- 1,028 reproduced, 0 promoted.
- 301 AAPCS_CONFIRMED; for 184 of them every crossed callee passes a structural callee-save audit (72 of 123 callees).
- The checker now treats `svc` as a call (0 result changes).

**4. Unresolved values.**

- 83 unresolved, 0 dereferenced.
- All 37 exact global stores have readers; following the 8 readers gives 5 non-pointer and 3 unresolved, with 0 dereferences.

**5. hide-films (card films).** Implemented in our emulator mod using FujiMod's `films.hidden` format. 15 replay tests, including image and recipe regressions. The tracker stays NOT_IMPLEMENTED (partial).

**6. Command dial.**

- Firmware descriptor (GPIO 3.8/3.9) and transition table located; they equal upstream's.
- In the emulator, one modeled detent moves two Q rows.
- Physical rotation sense and the event mapping are unresolved.

**7. Tracker.** 0 status changes (3 EMULATOR_ONLY, 53 NOT_IMPLEMENTED).

## M29 priorities (ranked)

1. **Re-scope the candidate formally.**
   - Replace [0x4D0000, 0x640000) with [0x4D0000, 0x600000) in every standing document and tool default.
   - Write a hazard test that every language row's destination stays outside whatever range remains.
2. **hide-films, the rest:** built-in films (filter the host-built picker rows), the default hidden set, the HIDE FILMS page, in the emulator.
3. **Run-time DMA destinations:**
   - the NAND table rows (all languages), SD and memory DMA descriptor sources;
   - an emulator write-watch over [0x4D0000, 0x600000) across language changes, card I/O, movie and Wi-Fi.
4. **AAPCS:** bound the 51 failing callees (indirect-call targets, the svc handler) to lift more of the 301 sites.
5. **Command dial:** trace decoder result 1/2 to events 43/44; calibrate the detent model; leave the physical sense open until there is evidence.
6. **The 3 unresolved readers** and the 55 non-exact global stores.

## Standing constraints (unchanged)

- No camera, USB, FF80 command, ROM or flash capture, SD media, DAT image or RAM payload.
- Jake's checkout is read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0 (attribute anything adapted; nothing was adapted in M28).
- Records are immutable. Test counts come only from the runner.
