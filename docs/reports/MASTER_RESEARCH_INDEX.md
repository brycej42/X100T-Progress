# X100T master research index

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Workspace: `.tools/x100t-dev/` in the private upstream repository checkout. It is git-ignored, so nothing here reaches a shared repository.

## Start here

| Document | Purpose |
|---|---|
| `VERIFIED_FINDINGS.md` | Every claim, graded Verified, Inferred or Unknown |
| `X100T_IMPLEMENTATION_STATUS.md` | What works, what is simulated, blockers |
| `X100T_EMULATOR_ROADMAP.md` | 15 milestones, X100T vs X70, next steps |
| `X100T_FILM_SIMULATION_PORT.md` | Stock films and the added-film port |
| `X100T_FEATURE_MATRIX.md` | All 29 FujiMod mods |
| `TEST_RESULTS.md` | Exact test commands and results |
| `X100T_CAPTURE_TRACE.md` | S2 trace, X70 comparison, rendering cause |
| `X100T_MOD_TARGET_CANDIDATE.md` | Local target and validation |
| `X100VI_FILM_REFERENCE.md` | X100VI inputs and existing research |
| `JAKE_REPORT_DRAFT.md` | Draft setter report; not sent |
| `X100T_SYMBOL_AUDIT.md` | Twelve setters: bounds, code, callers, confidence |
| `CLAUDE_HANDOFF.md` | How to resume |

## Prior research (preserved, unchanged)

| Source | Contents |
|---|---|

## Local evidence

| Path | Contents |
|---|---|
| `reports/boot-strict-1/` | Strict boot trace to the bus 1 refusal |
| `reports/menu-run-1/`, `menu-run-2/` | Native menu screens; Velvia selection |
| `reports/rec-sweep-1/` | All 11 films in real REC |
| `reports/shutter-photo-1/` | First stock JPEG |
| `reports/film-capture-1/` | JPEGs under four films |
| `reports/film-capture-all/` | JPEGs under all 11 films |
| `reports/mod-target-generated/` | Fresh location output |
| `reports/corpus-verify-*.json` | Corpus verification |
| `reports/donor-report.json` | X70 name coverage of X100T |
| `reports/x70-release-trace.json` | X70 control trace |
| `reports/film-sweep-1/` | Older setup-state sweep |
| `reports/cfg-defaults-x100t-300M.bin` | Stock default cfgdata from the booted firmware. Derived firmware data: keep private |
| `reports/x100t-recipes-srgb.json` | X100T film recipes |
| `reports/function-map.json` | X70 to X100T shape candidates |
| `reports/input-setter-corrections.json` | Trace-verified setter addresses |
| `reports/mod-symbols.json` | Per-mod symbol resolution |
| `reports/plan-1.txt`, `plan-2.txt` | Real `tools.bringup x100t --plan` output |
| `reports/failed-export-jdk25/` | First corpus attempt, kept as evidence |

## Generated analysis

- `.tools/corpus/x100t-111/`: Ghidra 12.1.4 corpus.
- `.tools/firmware/x100t-111/`: unpacked sections and ELF.

## Key repository sources (Jake)

- `tools/film_sim_recipes.py`, `emulator/film_stage.py`, `research/film-simulation.md`
- `tools/bringup/physical_keys.py`, `tools/export_arm_corpus.py`, `tools/arm_corpus.py`
- `lib/films` (private source), `film-sims` (private source)

- `X100T_MOD_BUILD.md`: film-sims build attempt, why it stops, and what the port needs.
- `X100T_FILM_PROCESSING_REPORT.md`: processing-only prototype build report and blockers.
- `X100T_FILM_REGISTER_COMPARISON.md`: generated register differences.
- `X100T_FILM_MENU_REPORT.md`: gain_b, Neutral, native film menu, unsupported paths.
- `X100T_POWER_CYCLE_REPORT.md`: clean shutdown, persistence, no-adapter behavior, boot install.
- `X100T_PLAYBACK_REPORT.md`: native playback, FilmMode metadata, charge bank audit.
- `X100T_NEXT_MILESTONE.md`: bracket capture, Q/Fn and film editor plan.
- `X100T_BRACKET_REPORT.md`: bracket blocker, slot structure, Fn, Q and editor contracts.
- [X100T_FILM_UI_REPORT.md](X100T_FILM_UI_REPORT.md): film icons, descriptions, picker order and native surfaces

## Added 2026-11-05

- `X100T_PROGRESS.md`: Completed, In Progress, Next and Blocked per workstream.
- `X100T_BOOT_RESEARCH.md`, `X100T_MEMORY_SAFETY.md`, `X100T_RECOVERY_ASSESSMENT.md`, `X100T_PHYSICAL_TEST_READINESS.md`: Track B.
- `X100T_ACROS_RESEARCH.md`: Track C.
- `X100T_GRAIN_RESEARCH.md`, `X100T_GRAIN_ENGINE_DESIGN.md`, `X100T_GRAIN_PERFORMANCE.md`, `X100T_GRAIN_REFERENCE_COMPARISON.md`: Track D.
- `X100T_FEATURE_MATRIX.md`: regenerated for all 29 modules.
- `X100T_HEYTCHAP_AUDIT.md`: unmerged X70 contributor work checked against X100T.
