# X100T milestone 30: memory hazard refinement (Gates 1–5, 7)

*X100T research and development by Bryce Joles. Font-bank location first published by Christopher Rudmin (a private upstream change); SoC block names from FujiMod's EXR II catalog (Jake Teton-Landis, GPL-2.0; read only).*

2026-11-19. **NO SAFE REGION VERIFIED. No camera.** Candidate: [0x4D0000, 0x600000) (`reports/m29_tools/regions.py`).

## Gate 1: every flash→RAM read, modeled

Tool: `reports/m30_tools/nand_model.py`. Record: `reports/m30-prov/nand_model.json`. Instruction contexts: `nand_unknown_contexts.txt`.

**Correction to the brief.** The language table is in the firmware image at `0xaecfb8` (not "flash 0xAECFB0"). Its rows are (flash offset, 0x20000 blocks, RAM destination); the flash offsets start at `0x1700000`.

**The 24 reader call sites.** Taken one level further (callers of argument-destination functions are evaluated), they give 59 modeled rows:

| Kind | Rows | Result |
|---|---|---|
| Table loaders (bounded `cmp`): text 0x94e248 (35), font `flashloader_overlay_action` 0x94e35c (7), 0x94e444 (3) | 45 | text → [0x600000, 0x640000) STOCK_COVERED_HAZARD ×35; font → within [0x6e0000, 0x840000) ×7 (a private upstream change bank); 0x94e444 → [0x840000, 0x8a0000) ×3. **None reaches the candidate.** |
| Argument-destination functions, per caller | 13 | 2 callers of 0x94de5c pass `0x426fe000` (physical 0x26fe000, above the candidate); 6 callers and 5 functions with no direct caller are **UNKNOWN** |
| Object-driven (`[obj+4]`) | 3 | **UNKNOWN** |
| Exact | 2 | `0x449c4000` (physical 0x9c4000, above the candidate); `0xc6c0e0` + 1 block (outside) |
| Wrapper 0x94cd3c | 1 | no effect of its own |

**Monotonicity, a stated assumption.** The reader fills upward and a transfer is under 128 MiB. A destination physically at or above 0x600000 therefore cannot reach the candidate.

**Overlap with the candidate: 0 modeled rows. UNKNOWN: 14.**

**Development defect found and fixed.** Argument-destination functions with no direct caller had been dropped silently. They now produce UNKNOWN rows (5).

**Hazard tests.** Effect classification at both edges and through the DMA alias; patched table rows (M29); table-loader bounds and bases read from the instructions.

**Conservation.** The instruction-level census is unchanged: oracle v3, 624,796 + 558,682 sites, effects as recorded. The NAND model is an additional effect layer over 24 call sites. It is not merged into the per-site census, so census totals do not change. "Sum of effect widths equals site footprints" holds per site in the census (M22 effect conservation); the brief's form of it is not a census identity.

## Gate 2: the 15 candidate-valued register writes

Record: `reports/m30-prov/mmio_values.json`. Writers were captured by the MMIO watch in a stock-only session; contexts are in `mmio_writer_contexts.txt`.

| Formation | Pairs | Writers | Evidence |
|---|---|---|---|
| Fields composed from zero | 3 | 0x930064, 0x931300 (statistics windows 0xfff18104/0xfff18304); 0x935880 (decompressor 0xfff4303c = height 0x50, width 0xa0) | `mov r3,#0` followed only by `bfi` before the store (test) |
| Field inserted | 1 | 0x925a84 (image input 0xfff1009c) | `bfi` into a register whose other bits come from earlier code |
| Run-time struct copy | 1 | 0x146cab0 (face detector 0xfff142d0) | the source is writable; the image word differs from the run-time value |
| Table upload | 10 | 0x97e034 (blocks 0xfff19xxx, 0xfff44xxx, 0xfff45xxx) | generic word-copy loop; M18 forensics read them as packed pairs |

**All 15 stay UNKNOWN.** Formation is evidence about the value, not about how the device uses the register. The three field-composed values are dimension and window geometry by construction, the strongest evidence that they are not addresses, but that is not a device proof.

## Gate 3: scenarios (stock only, RAM write watch drained per stage)

Record: `reports/m30-prov/scenarios/`.

| Scenario | Result |
|---|---|
| Boot, photo (SD write), playback, film bracketing | **0 writes** in [0x4D0000, 0x600000); no watch violation |
| Movie | **Refused by the emulator** ("warp geometry exceeds packed422 endpoint law") after DRIVE → movie: NOT-EXERCISED |
| Card eject | Not reached; the session stops at a refusal. M29 showed eject drops the modeled supply. NOT-EXERCISED |
| Language change | No checked input path. NOT-EXERCISED; all 35 language rows are modeled statically (Gate 1) |
| Wi-Fi button | No checked body input. NOT-EXERCISED |

Absence of writes in exercised scenarios is not evidence of absence.

## Gate 4: ABI and control flow

- **Unchanged.** 1,028 held sites stay UNKNOWN; 301 AAPCS_CONFIRMED, 184 with structurally audited callees. M29's trace: 28 of 51 failing callees, 14.7 M comparisons, 0 violations. **No site promoted:** no independent strict proof exists.
- **The 23 callees never exercised** stay unchecked. Their failure reasons are static: 40 indirect calls, 10 `svc`, 1 register-bounded switch over all 51.
- **Supervisor calls.** The run-time SVC vector is `0x401b4`. `svc #0` executes `bx r0`, an unbounded privileged call-through; any other immediate takes a register-save and dump path. **Not modeled.**
- **Negative control** (`test_indirect_call_into_a_clobbering_callee_is_caught`): an indirect call to a callee that clobbers r4 is refused by the STRICT checker and by the callee-save auditor. AAPCS mode alone accepts it, which is why AAPCS results are never promoted.

## Gate 5: the 46 values

Record: `reports/m30-prov/values_46.json`, all 83 rows with region and status.

- **83 = 46 in the candidate + 37 in the excluded bank**, matched by address to M29.
- The 46 were re-explored at depth 8 with a 40,000-state budget (M26 used 4 and 4,000).
  - **0 dereferenced.**
  - `0x1da5478` (formerly DEPTH_LIMIT) now closes on every explored path: **PROVEN_NON_POINTER_EXPLORED**, the same bounded meaning as M26.
  - 44 UNKNOWN.
  - **0x10BB480 ("A:\")** is labeled **UNSAFE_ESCAPE**, because its stack slot's address escapes.
- Metamorphic boundary tests: 0x4CFFFF / 0x4D0000 / 0x5FFFFF / 0x600000 / 0x63FFFF / 0x640000 classify as OUTSIDE / RETAINED / RETAINED / HAZARD / HAZARD / OUTSIDE.

## Gate 7: dial

Unchanged; see M29.

- The firmware emits one event per half quadrature cycle.
- The emulator's modeled detent is a full cycle (two events).
- Calibration needs native encoder support and physical evidence (**OFFLINE-REQUIRED**). Nothing was changed.
- `+0x1350` is the menu's open flag (M27 tests). The Q film tile used by the dial probes is not the menu cursor.

## Remaining blockers

- 14 UNKNOWN NAND reads;
- 15 UNKNOWN candidate-valued register writes;
- all DMA masters with run-time destinations;
- unexercised scenarios: movie, eject, language, Wi-Fi;
- 1,028 held sites;
- 44 UNKNOWN values plus 1 UNSAFE_ESCAPE;
- interrupts, the allocator and the cache.

**No safe region.**
