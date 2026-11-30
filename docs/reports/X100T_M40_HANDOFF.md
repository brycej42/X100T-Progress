# X100T milestone 40: handoff, corrections and M41 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (a private upstream change; fujimod#657, #666) and andywot (a private upstream change). X100VI film backports by Christopher Rudmin (a private upstream change). X30 warp work by frogboy33b. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL or the private upstream repository code was reused, built or copied.*

2026-11-28.

## Reports

- `X100T_M40_EMULATOR_IDENTITY.md`: Gate 1, the enforced fork
- `X100T_M40_NATIVE_CRASH.md`: Gate 2
- `X100T_M40_RECIPE_LIBRARY.md`: Gates 4–5, the recipe browser and host grain
- `X100T_M40_FEATURE_PARITY.md`: FujiMod 0.2.0 parity update
- `X100T_M40_UPSTREAM_RECONCILIATION.md`: the Discord and upstream-PR reconciliation, and the contribution inventory

## Acceptance

| Criterion | Result |
|---|---|
| The wrong emulator cannot run through normal workflows | **Yes.** `import x100t_dev` and the shims' `import fujimod` hook select the fork and verify its complete SHA-256 before loading; anything else raises `EmulatorIdentityError`. pytest verifies before collection. 18 tests, including test doubles for every rejection case |
| A fresh shell runs the approved fork without setup | **Yes.** `x100t-run.sh`, from Git Bash with a stripped environment, sources `env.sh` and `fork_env.sh` itself (test and the two positive runs) |
| Every emulator run records verified identity | **Yes for M40 runs.** `run.json` → `emulator` {path, size, sha256}, plus `reports/launch-log/` records. Earlier milestones' runs predate it |
| The native crash is reported independently and accurately | `X100T_M40_NATIVE_CRASH.md`: still reproducible; it needs the saved change, the recall and the shot (**not** a hidden film); no mod corruption found; not fixed |
| The M38 icon fix remains correct | the M38 and M39 icon tests pass in the regression; the M39 fork runs matched the M38 runs exactly |
| The M39 recipe library remains compatible | 27 library tests pass; the exchange format is unchanged |
| New host features have tests and a clear status | recipe browser (16), host grain (14), X100T film-library facts (2); host only |
| Protected sources and firmware unchanged | verified at the seal (below) |

## Results

1. **Tests:** **2,203 passed, 0 failed, 0 skipped**, exit 0, 368.06 s, 2026-11-28 01:51:04 → 01:57:15 −06:00, run alone (`reports/m40-prov/final/`), on the verified fork (`emulator-header.txt`: `bd5b709e…ada8`). Tiers: 1,067 replay, 952 host, 128 static, 56 boot. Freeze: 2,572 inputs, **0 input mutations**; the 4 raw differences are generated outputs in the run directory. Baseline: 2,137 passed, 0 input mutations
2. **Power-off on the fork:** stock-only (`m40-identity-stock-poweroff`, supply-off s117) and mod-loaded (`m40-identity-mod-poweroff`, recall and shot, s106) both complete, with identity recorded.
3. **Upstream** (verified with read-only `gh api`):
   - a private upstream change (SD boot v2 on the X100T) is merged; a private upstream change (15 mods) is open.
   - Upstream's X100T film, recipe and still-pass mods are blocked on symbols **we have located**: seven `lib/films` symbols, re-derived from the firmware bytes (`x100t_film_lib_facts.json`), plus three of the five still-plane fields.
   - a private upstream change's branch carries an X100T PROVIA calibration.
   - fujimod#657 duplicates our fork's chip-10 model; fujimod#666's X100T setting ids match ours.
4. **F14:** the storage handler for request `0x2C18`, the asynchronous file read (`storage_read_async_wrapper`). Its destination is the caller's buffer, so it stays UNKNOWN. Ledger: 8 conditional, 1 observed outside, 1 unknown; 0 proven.
5. **Physical readiness:** unchanged. Upstream reports SD boot v2 and a NAND install on a real X100T; that is their implementation's evidence and does not make ours safe.

## Files

| File | Change |
|---|---|
| `src/x100t_dev/emulator_identity.py`, `launch.py`; `x100t-run.sh` | new: identity guard and launcher |
| `src/x100t_dev/__init__.py`; `shims/sitecustomize.py`; `tests/conftest.py` | guard installed (pre-change copies in `reports/m40-prov/*.m39`) |
| `src/x100t_dev/still_effects.py` | `run.json` records `emulator` |
| `src/x100t_dev/custom_run.py`, `film_surfaces.py`, `nested_menu_run.py` | launch `still_effects` through `x100t_dev.launch` |
| `src/x100t_dev/recipe_library.py` | `replace`, two card-film accessors |
| `src/x100t_dev/recipe_browser.py`, `host_grain.py` | new host features |
| `tests/test_m40_*.py` | new tests |
| `reports/m40_tools/*.py` | crash probe and runs, identity runs, state diff, F14 ledger, parity overlay, X100T film facts, end record |
| `X100T_M40_*.md`, standing docs | reports |

**Unchanged:** the mod (`mod/`), both FujiMod trees, Jake's checkout and the firmware. Nothing was submitted or sent.

## Corrections

| # | Earlier claim | Correction |
|---|---|---|
| 73 | M38–M39: the crash needs a hidden film | With the current mod on the fork it needs the saved change, the recall and the shot; the hidden film is not needed (`visible` crashes). M38's removals used the pre-fix mod on the workspace emulator |
| 74 | M38 report: "native crash only when the mod is loaded … hidden film" (cited in the M39 and M40 briefs) | As 73 |
| 75 | M39: the record writer's docstring said "m38-* run.json" | Corrected in the M40 writer. The sealed M39 file is unchanged |
| 76 | M38/M39 handoffs: reporting the crash and the refusal to Jake as possible FujiMod gaps | The refusal is not a gap (fujimod#657 declares chip 10). The crash remains reportable |

## M41 plan (ranked)

1. **Your decision:** offer the X100T `lib/films` facts (and the three still-plane fields) to upstream. It would unblock their X100T film, recipe and hide-film mods and a private upstream change port. Nothing is sent without your word.
2. Measure `still_raf_preview_width` and `still_timer_reload` in our emulator, which completes the still-pass blocker.
3. The crash: checkpoint before power-off and restore mod state step by step, starting from the second settings save.
4. Stop: our own installation work, our own native-settings catalog, our own X100VI film port.
5. Host features only where upstream has nothing comparable.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
