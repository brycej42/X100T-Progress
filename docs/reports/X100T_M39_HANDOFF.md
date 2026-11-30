# X100T milestone 39: handoff, corrections and M40 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (FujiMod #378/#379) and andywot. X30 warp work upstream by frogboy33b. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused, built or copied.*

2026-11-22.

## Reports

- `X100T_M39_POWER_OFF.md` (Gate 1)
- `X100T_M39_NATIVE_CRASH.md` (Gate 2)
- `X100T_M39_FLASH_AND_SAFETY.md` (Gates 4–6)
- `X100T_M39_FUJIMOD_PARITY.md` (addendum: inventory, priorities, effects roadmap, tracker)

## Mandatory final reporting

| Question | Answer |
|---|---|
| Does the universal bus1 refusal still reproduce? | **Only on the workspace FujiMod emulator (`e9d6c57f…`)**, where it reproduces in every power-off: stock or mod, fresh or saved, after boot, a menu, a shot or a recall. It is **not universal**. On the project's fork emulator (`bd5b709e…`) it does not occur |
| Does stock-only power-off complete? | **Yes, on the fork:** `m39-bus1-fork-stock-fresh-boot`, supply-off at second 117. On the workspace build, no: refused at second 116 |
| Does the mod-specific native crash still reproduce? | **Yes**, on both builds, deterministically, with the M38 fix loaded (`m39-fork-crash-full`: `0xC0000005`, fatal chunk from instruction 21,061,150,000) |
| Do the two failures interact? | **No.** The crash comes at second 39 of power-off; the device-`0x0A` access comes at second 105 or later. The crash also happens on the fork, where that access is modeled. Both builds run identically up to the crash |
| Was either root cause established? | **The refusal: yes.** M38's runs (and M39's first) were launched without `fork_env.sh`, so they loaded the workspace build, which has no model for bus1 device `0x0A` (the firmware writes its register `0x0C` bit 4 during every auto power-off). **The crash: no.** It is localized but not explained |
| Was any code changed? | **Yes, outside the emulator and the mod:**<br>• new: `src/x100t_dev/recipe_library.py` (host library);<br>• new M39 tools and tests;<br>• `tests/conftest.py` (registration).<br>**No change to the mod, `still_effects.py`, the exchange format, or FujiMod.** The refusal was not bypassed |
| Does a regression demonstrate a real fix? | **For the refusal: no code fix is needed or claimed.** Selecting the fork restores completed power-offs, as the fork runs show. **For the crash: no fix.** The four-condition route still crashes. The test suite passing says nothing about shutdown |

## Results

1. **Tests:** **2,137 passed, 0 failed, 0 skipped**, exit 0, 307.93 s, 2026-11-21 23:23:36 → 23:28:46 −06:00, run alone in the foreground (`reports/m39-prov/final/`). Tiers: 1,056 replay, 897 host, 128 static, 56 boot. Freeze: 2,421 inputs, **0 input mutations**; the raw comparison shows 3 differences, all generated outputs the run wrote into its own directory. Baseline 2,073 passed, 0 failed, 0 skipped, 0 input mutations (`reports/m39-prov/baseline/`). **New tests:**
   - `test_m39_gates.py`: host, 13;
   - `test_m39_recipe_library.py`: host, 27, written first (red log `reports/m39-prov/red/`);
   - `test_m39_scenarios.py`: replay, 24.
2. **Icon fix (Gate 3) re-verified on the fork:** all ten scenarios (`m39-fork-*`) match the M38 workspace runs exactly:
   - per-slot values, icons, draw calls and picker rows are identical;
   - both lists, C1–C7, hidden and visible films, all-hidden, card film 202, and the missing card film (no icon) are covered;
   - OK, Cancel, a deliberate save, recall and restart are covered.

   The exchange and JPEG regression was **not** rerun on the fork. M38's run used the workspace build, and the icon runs show the two builds agree on these paths.
3. **Flash sites:** F11 is CONDITIONAL_BOUND (constant destination `0x426FE000` and length `0x20000`; the third route is unreferenced). F14 stays UNKNOWN (reached through a function table, run-time destination). The ledger: 8 conditional, 1 observed outside, 1 unknown; 0 proven.
4. **Section table:** a new forward method from the 16 accessor calls found 0 stores through a table pointer, and 1 read-only escape. That is not a bound. 490,397 stores remain without established bounds.
5. **Movie:** the warp table pointer is chosen in builder `0x117d54c`: `0x157605c` or null, depending on a flag and the mode. NOT-EXERCISED. **Wi-Fi:** NOT-EXERCISED.
6. **FujiMod 0.2.0 parity:**
   - 56 documented features; none documented for the X100T; the firmware mod is not open source.
   - X100T states: host 4, emulator 2, both 3, blocked 13, not implemented 34; none camera-ready.
   - The host recipe library (255 recipes, 7 favorites) is implemented, with exact `x100t-card-exchange-1` round trips.
7. **Integrity:** `records/m39-end`. The firmware, Jake's checkout (HEAD `<private rev>`, 20 modified, 0 untracked) and both FujiMod trees are unchanged. Earlier records were preserved.

## Files

| File | Change |
|---|---|
| `src/x100t_dev/recipe_library.py` | new: host recipe library |
| `tests/test_m39_*.py`, `tests/conftest.py` | new tests; registration |
| `reports/m39_tools/*.py` | bus1 probe and matrix, harness pair, parity facts and inventory, section-table flow, flash ledger |
| `X100T_M39_*.md`, standing docs | reports |
| `.tools/x100t-m37src/` | **isolated working copy** (the sealed M37 `still_effects.py`, plus junctions to `adapted/`, `reports/`, `x100vi/`) used for the harness comparison; outside the sealed trees |

## Corrections

| # | Earlier claim | Correction |
|---|---|---|
| 68 | M38: power-offs that completed in M37 now end in a bus1 refusal, with or without the mod; "cause unidentified" | Cause identified. After the conversation resumed (about 02:00, 2026-11-21), runs were launched with `env.sh` only, not `env.sh` plus `fork_env.sh` as M37's were. They loaded the workspace FujiMod emulator (`e9d6c57f…`), which has no model for bus1 device `0x0A`. On the fork (`bd5b709e…`) the same power-offs complete |
| 69 | M38: "no file a run reads changed" was taken as excluding every input | True of files, but the process environment (`PYTHONPATH`) selects the emulator build. The tree hashes did not include which build a run loads |
| 70 | M39 brief: the refusal is "universal" | Only on the workspace emulator. It is a model limitation of that build, not a firmware or mod regression |
| 71 | M38: the icon fix, the exchange regression and the crash reproductions were run "in the emulator" | They ran on the workspace build, not the project's fork. M39 reran the icon scenarios and the crash on the fork (results in `X100T_M39_HANDOFF.md`) |
| 72 | M38 handoff: the crash "needs the mod" and the four conditions; the next step is reporting the refusal as a FujiMod gap | The crash is independent of the refusal (second 39 versus 105+; it reproduces on the fork). The refusal is not a FujiMod gap to report for the fork, which models the device |

## M40 plan (ranked)

1. **Make the emulator choice explicit and checked.** Have run tools record the loaded native module's path and hash in every `run.json`, and refuse to run when it is not the fork. Today only the bus1 probe records it. This prevents a repeat of M38's error.
2. **The crash:** checkpoint before power-off and bisect the mod state (picker rows, `also_keep`, slot hooks); then instrument the mod's store instructions from the recall to the crash, read only. Whether to report it to Jake is your decision.
3. **Host features:** custom film curves and tone controls (recipe presets such as D RANGE PRIORITY); the first host JPEG effects, each on copies with a recorded seed.
4. **F14:** trace the table at `0xb46aac` and its callers to the request that sets `[req+0xC]`.
5. **Section table:** follow branches in the forward method, and go to two call levels, with the same controls.
6. **Movie:** find which mode value is movie recording at `0x117d930`.
7. **Wi-Fi:** only with your written authorization.

## Constraints (unchanged)

- No camera, USB, FF80 command, service or updater path, SD boot media, DAT image or physical firmware output.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
