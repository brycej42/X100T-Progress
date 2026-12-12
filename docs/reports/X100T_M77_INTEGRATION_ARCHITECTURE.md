# X100T M77: integration architecture

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Layers

| Layer | M77 owner | Upstream relationship |
|---|---|---|
| Firmware | stock X100T 1.11, 53,086,984 B, `8c84b29e...` | read only, verified fail-closed before every seal |
| Regression emulator | approved fork `bd5b709e...` plus runtime correction `1df1d8e8...` | unchanged in M77 |
| Experimental emulators | build 4 (default), build 5 (FujiMod `4ecd0dcc` + P12) | build 5 is upstream main used unmodified apart from one catalog fact; opt-in through `X100T_EXPERIMENTAL_BUILD` |
| Install plan | recorded by the approved emulator (`reports/m63_tools/install_plan.py`) | ours |
| Mod | `mod/*.c`, linked into the 327,680-byte region | ours; no upstream source copied in M77 |
| Host tools | `src/x100t_dev`, `reports/m77_tools` | ours |

## Rules kept

- **One emulator decides regressions.** Only the approved emulator records plans and runs the regression. Builds 4 and 5 replay a recorded plan and verify every recorded read before installing it (`experimental/m63_loader`).
- **Opt-in builds.** The build is chosen by name from a fixed table (`loader.BUILDS`): build 4 or 5, each pinned by binary SHA-256. Any other value is refused, and an unset value means build 4.
- **Inputs, not program state.** Build 5's new inputs (eye-sensor status, virtual access point) are device inputs declared by FujiMod. The runner's `EYE:` step and `--access-point` option pass them to the board, never to RAM.
- **No source without provenance.** Every component used is listed in X100T_M77_SOURCE_PROVENANCE.md. the private upstream repository has no license file, so nothing is copied from it. FujiMod is GPL-2.0-only and is used as a separate built tool, not linked into the mod.

## M77 changes

| Area | Change | Files |
|---|---|---|
| Seals | structural output isolation: staging directory, refuse self, outputs, active writers | `src/x100t_dev/seal_snapshot.py`, `tests/test_m77_seal_isolation.py` |
| Recipes | NAME RECIPE: NEW RECIPE row, named save, duplicate refusal, numbering fix | `mod/x100t_text_entry.[ch]`, `mod/x100t_fx_recipes.c`, `src/x100t_dev/fx_menu.py` |
| Experimental loader | build table, `EYE:` step, `--access-point` | `experimental/m63_loader/{loader,run,test_loader}.py` |
| Evidence | qualification, naming, eye sensor, wireless runs | `reports/m77-prov`, `reports/m77_tools` |

The dependency graph is machine-readable in `X100T_DEPENDENCY_GRAPH.json`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
