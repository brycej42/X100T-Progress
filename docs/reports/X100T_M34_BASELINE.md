# X100T milestone 34: baseline (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-19. **No camera.**

| Check | Result |
|---|---|
| `records/m33-end` | **503 of 503** verify |
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | **HEAD** `<private rev>`; status and submodules identical to `m33-end`. Its local `origin/main` is `<private rev>` (it moves; nothing here fetches) |
| FujiMod fork | `8ecd0309` (unchanged pin) |
| Processes | none of ours |
| Frozen regression | **1,910 passed, 0 failed, 0 skipped, exit 0, 297.99 s** (18:04:33 → 18:09:33 −06:00); 1,838 input files hashed before and after, **0 differences** (`reports/m34-prov/baseline/`) |

**Isolation.** The brief asked for "a new isolated workspace". Copying the multi-gigabyte workspace was not practical. The run used the M32 method instead: the suite runs alone, and every input it reads is hashed before and after. That proves nothing changed during the run.

## Corrections to the M33 audit text

| Audit said | Record |
|---|---|
| Jake's `origin/main` is `<private rev>` | `<private rev>` is **HEAD**; `origin/main` has moved (`<private rev>`) |
| Sepia is ID 24 | Sepia is **5**; 24 is card film 200 |
| "56 new boot-related tests" | the 56 boot tests are existing ones, run on the fixed mod; M33 added 43 |
| FujiMod #379 is a "merged draft" | **open**, not merged, not a draft |
| Wi-Fi reaches Wireless Communication "in the emulator" | upstream's claim for its browser module; not verified here |
| "12 proven outside" | the 12 non-UNKNOWN sites include a wrapper, a disabled table, a bounded site and EXACT sites under the ascending-fill assumption |
| FujiMod treats the 15 register writes as safe sizes | 10 compared with FujiMod models; 5 have no model; all UNKNOWN |
| "stack-pointer escape" at 0x10BB480 | the **address of a stack slot** escapes |
| the M33 memory recheck covered photo, playback, wireless and eject | M33 covered boot and language; the rest was M32 |
| "new files are in our private branches" | no branches: uncommitted files in the workspace |
