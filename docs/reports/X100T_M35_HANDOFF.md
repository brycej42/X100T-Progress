# X100T milestone 35: handoff, gate reports and M36 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (FujiMod #378/#379, a private upstream change/#990/#1191/#1198) and andywot. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused or built.*

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

The FujiMod pin was not moved and nothing was merged, as decided.

## Gate 0: baseline

| Check | Result |
|---|---|
| `records/m34-end` | 487/487 |
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e…60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; 20 modified, 0 untracked; status and submodules identical to `m34-end` |
| FujiMod | the fork is a plain copy (no git), so it is checked by tree hash: `fork/fujimod` 2,860 files `6bd932b9…`, workspace `fujimod` 3,235 files `e9f89e2f…` (`reports/m35-prov/baseline/fujimod-trees.txt`, the reference from now on) |
| Frozen regression | **1,952 passed, 0 failed, 0 skipped, exit 0, 303.48 s**; 1,900 input files hashed before and after, 0 differences |

## Gates 1–6: Wi-Fi

See `X100T_M35_WIFI_AUDIT.md`. In short:

- **#378** (`2ed87ded`, branch `fujimod-x100t-v2`) and **#379** (`e8a9178b`, branch `x100t-features-v2`) are open, by itsties. #379 contains #378.
- The Wi-Fi button is **KEY_FUNCTION, GPIO 2.11, row 61** (`c259aa8bc2`, catalog data only).
- `capability_reply` (`e0fa9c3e01`) only plumbs an option into a model that, upstream, already takes a capability body.
- **Gate 2 stopped.** Our pin's MT5931 model refuses query 0x80 with no option to change that. The model support came from upstream `main` commits outside #378/#379. The workspace has no Rust toolchain, and the button binding spans two catalogs plus generated files written for a far newer base. A spike limited to the PR changes could not have worked, and a broader one would no longer be "only #378/#379".
- **Gates 4 and 5 were not run.** Wi-Fi stays **NOT-EXERCISED**.
- **Gate 3 (run):** the stock key transport refuses the Wi-Fi key ("lacks one checked body input: WLAN") before the firmware sees it, so no MT5931 query occurs. The rest of the stock session is normal.
- **Gate 6:** every M35 stock session wrote **0 bytes** to the candidate.

## Gate 7: hidden-film picker residue (fixed)

**Fix** (`mod/x100t_fx_profiles.c`; pre-change copy in `reports/m35-prov/x100t_fx_profiles.c.m34`):

- `x100t_fx_context` keeps its old body, byte-identical, as `context_close`.
- It then calls `fx_film_rows_follow()` whenever a menu or popup closes.
- This runs after any canceled C1–C7 preview is restored.

| Run | Live film | Rows |
|---|---|---|
| `m35-fix-pick-cancel` | 5 → 5 | Sepia stays (it is current) |
| `m35-fix-pick-up` | 5 → 10 | **Sepia gone at once** (in M34 it lingered) |
| `m35-fix-pick-up-down` | 5 → 10 → 24 | DOWN from Monochrome+G lands on card film 200: the hidden film can no longer be picked |
| `m35-fix-q-dial` | 5 → 25 | **Sepia gone** after Q closes |

All four pickers carry identical tables, in stock's order, with no duplicates. Image planes are unchanged from the matching M34 runs.

**The brief's test, adjusted.** It asked to "pick back the hidden film via next/prev". After the fix that is impossible by design: the row is gone. The test checks that next/prev skips it instead.

The Fn and custom pickers were not driven (no checked route); their tables equal the others.

## Gate 8: movie (reconfirmed, no change)

Stock: 56 warp writes, and the single failing rule is that **0x30 = 0x00040004** and **0x48 = 0x03E003E0** must be zero. NOT-EXERCISED. No model change.

## Gate 9: stock memory

Boot, language change and restore, with the whole candidate and its first and last pages watched: **0 writes**. The bank reloads at 0x600000 and 0x620000. The boot edge blocks are unchanged: F16 ends at 0x4D0000 and F19 starts at 0x640000 (static `section_table` entries 2 and 3). Flash, DMA, register, value and ABI results are unchanged.

## Gate 10: regression

**1,971 passed, 0 failed, 0 skipped** (968 replay, 819 host, 128 static, 56 boot; 298.95 s, run alone, 1,938 files frozen). New tests:

- `test_m35_gates.py` (host, 8): the fix in source, the unchanged preview body, PR records, the row-61 binding, the reply commit, the pinned model, no toolchain, the tracker;
- `test_m35_scenarios.py` (replay, 11): cancel, leaving the hidden film ×3, the skip, order, unchanged images, the stock Wi-Fi refusal, the stock watch, the recheck, movie.

The M34 lingering-row test still passes on its recorded runs; its docstring marks them as pre-fix evidence. Tracker unchanged: 4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED.

## Corrections (continuing the ledger)

| # | Earlier claim | Correction |
|---|---|---|
| 46 | M35 brief: #378 and #379 are both on `itsties/fujimod-x100t-v2` | #378 `fujimod-x100t-v2`, #379 `x100t-features-v2` |
| 47 | M35 brief: the stock emulator "stops with an MT5931 query error" at the Wi-Fi button | The stock transport refuses the key; no query happens. The MT5931 refusal follows only after the button is bound (#378) |
| 48 | M35 brief: applying #378/#379 alone enables Wi-Fi on our pin | No: the MT5931 capability-body support is on upstream `main`, outside both PRs |
| 49 | M35 brief: "nonzero random 20-byte reply still allows (only presence/length matters)" | Unverified; that is upstream code we did not build. It stays a hypothesis |
| 50 | M34: the hidden row lingers after a direct pick | Fixed in M35 |
| 51 | M35 brief: "pick back the hidden film via next/prev" after the fix | Not possible by design; next/prev skip it |
| 52 | M35 brief: "FujiMod unchanged" via HEAD | The fork has no git; tree hashes are now the reference |

## M36 plan

1. **Wi-Fi decision (yours):**
   - (a) accept NOT-EXERCISED;
   - (b) a spike on upstream's own tree (#379 at `e8a9178b`) outside the workspace: download size stated first, toolchain copy of 1.36 GB, likely crate downloads, and a compatibility check of our harness against that FujiMod;
   - (c) a full pin move with regression.
2. **The other 10 UNKNOWN flash sites:** F03's callee indirect targets, and pointer tables.
3. **Assumption A for F16/F19:** a static census of stores that could reach [0x8A0040, 0x8A016C).
4. **Movie:** what warp 0x30/0x48 encode (writers 0x9394d0 and 0x9395a4).
5. **Checked routes** to the Fn and custom pickers, then drive them against the M35 fix.

## Constraints (unchanged)

- No camera, USB, FF80 command, service mode, ROM or flash capture, SD boot media, DAT image or RAM payload.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.
