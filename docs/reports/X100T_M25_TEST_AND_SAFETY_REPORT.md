# X100T milestone 25: tests and safety (Gates 7–8)

*X100T research and development by Bryce Joles.*

2026-11-16. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Regression

| Run | Result | Time | Log |
|---|---|---|---|
| Baseline (M24 reproduction) | 1,446 passed, 0 failed, 0 skipped, exit 0 | 270.29 s | `reports/pytest-m25-baseline.log` |
| Final (M0–M25) | **1,516 passed, 0 failed, 0 skipped, exit 0** | 275.52 s | `reports/pytest-m25-final.log` |

Final tiers: replay 850, host 482, static 128, boots 56. There were no interruptions, retries or failures. Command: `python -m pytest -p no:cacheprovider -p no:faulthandler -c pytest.ini --confcutdir=. --rootdir=. tests -q -rs`; Python 3.14.8, capstone 5.0.7, pytest 9.1.1.

## New tests (+70), by required category

| Category | Tests |
|---|---|
| Decoder disagreement | coprocessor field classes (9 parametrized) |
| Instruction-set mode ambiguity / havoc | undecodable word havocs registers |
| Candidate-pointer construction | real pointer dereferenced (direct and through a copy); compare-then-overwrite proven; scanner finds rotated `mov`, `movw`/`movt` and add chains; ignores out-of-range values |
| Boundaries | 0x4CFFFF/1, 0x4CFFFE/4, 0x4D0000/1, 0x63FFFF/1, 0x63FFFE/4, 0x640000/4, wrap 0xFFFFFFFE/4; unknown never NO_OVERLAP; PC-block crossing the candidate end |
| Stack overwrite / alias | stack store is an escape; taken-branch escape caught (the M24 error class) |
| Mutation | safe case + one store becomes a dereference |
| Effect-to-site conservation | census conservation and unchanged counts; ORACLE_ONLY all retained |
| Provenance integrity | m22-prov equals the recorded hashes; effect_records CLI refuses a default directory; exec units fail closed on hash mismatch; upstream unit hashes all match |
| Emulator feature acceptance | 31 recipe-editor tests against the real card parser |
| Film regression | all existing film, card-film, recipe, C1–C7, ISO and effect tests unchanged and passing |
| Negative configurations | 15 invalid recipe edits refused by editor and parser; native-only mode refuses mod films and effects |

The independent oracles are the production card parser (C, host-compiled with sanitizers), the architectural encoding table, and upstream unit hashes. They are not re-implementations of the code under test.

## Hazards carried forward unchanged (Gate 7)

| Hazard | Status |
|---|---|
| Mutable global pointers (LOADED_POINTER / BASE_TOP) | UNKNOWN |
| 104 escaping candidate-range constructions | UNKNOWN (new in M25) |
| Runtime DMA descriptor contents (NAND, SD, imaging, USB) | UNKNOWN / PHYSICAL-BLOCKED |
| Indirect, callback and interrupt writers | OPEN |
| Allocator and overlay behaviour | OPEN. Overlays are now censused statically, but the run-time overlay loading policy is unknown |
| SD `|0x40000000` alias versus physical SoC alias | UNKNOWN; not a physical fact |
| Instruction and data cache coherency | PHYSICAL-BLOCKED (upstream located the stock clean/invalidate routines; not verified on hardware) |
| Updater commit and rollback | UNKNOWN |
| X100T boot ROM / pre-loader | PHYSICAL-BLOCKED (an X70 ROM is not X100T evidence) |
| MAY_OVERLAP | 0x9B2560, 0xBC860C, 0x10AA438, and the new overlay4b 0x1D0E158 |

Candidate `[0x004D0000, 0x00640000)`: **NO CONFLICT IN ANALYZED PATHS — not SAFE.**

## Safety boundary

No camera, USB/FF80, ROM capture, RAM payload, DAT, SD image, bootable or installable artifact, or updater run. Jake's checkout was untouched (HEAD `<private rev>`, 0 untracked, status identical to m24-end). No `git commit`, `push` or `fetch`. Network access was limited to read-only GitHub API GETs and two read-only web fetches.
