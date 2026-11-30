# X100T milestone 11: sixteen-film qualification

*FujiMod and its card film rules by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Emulator only. **Decision: the default stays at four card films.**

## Gates

| # | Gate | Status | Evidence |
|---|---|---|---|
| 1 | All sixteen load deterministically | **Pass** | Mask `0xffff` in every sixteen-film run: `cap16-*` (M10), `ic16-*` (16 runs), `st-*` (5 runs) |
| 2 | 200–215 map to 24–39 | **Pass** | `st-forward` and `st-reverse` select every ID; stock's stored film equals the value each time (32 of 32) |
| 3 | Icons distinct and correct on every surface | **Not passed** | Distinct on all seven surfaces; the Q tile's two-digit and 5/6, 8/9 forms are not readable enough (`X100T_M11_ICON_ARCHITECTURE.md`) |
| 4 | Seven-switch crash | **Resolved as an emulator defect** | Not a mod or film-count defect: identical guest state restored never crashes (`X100T_M11_CRASH_ROOT_CAUSE.md`). The native fault itself is BLOCKED |
| 5 | Startup and enumeration reliable | **Pass** | M10 discovery set; load gate |
| 6 | No silent hiding under supported conditions | **Pass** | Bound 1,024; 302-entry folder found its films; larger folders cannot be built by the card tool (`X100T_M11_DIRECTORY_SCAN_LIMITS.md`) |
| 7 | Card absence, duplicates, corrupt files fail safely | **Partly**: emulated at four; duplicates and range at sixteen on the host only | M10 `dd-*`; `test_card_discovery.py` 16-slot tests |
| 8 | C1–C7 references compatible | **Partly**: C3 with film 215 (`cap16-save` → `cap16-boot`); other slots at four only | |
| 9 | Cold-boot persistence | **Pass** | `cap16-boot` |
| 10 | Missing-film fallback | **Partly**: emulated at four (`lc-gone`); not at sixteen | |
| 11 | References valid through repeated loading and switching | **Partly**: 117 switches at sixteen, shots equal; 20 reloads at four only | `X100T_M11_STRESS_TEST_RESULTS.md`, M10 `dd-reload` |
| 12 | Full regression suite | **Pass** | `X100T_MILESTONE11_TEST_REPORT.md` |
| 13 | Fresh firmware confirms | **Pass** for what was run | Fresh boots throughout |
| 14 | No new memory or UI instability | **Pass** for the mod; the emulator host defect remains | |
| 15 | Cost measured | **Pass** | Adapter 5,420 bytes at sixteen (4,028 at four); mod image 270,048 (270,016) |
| 16 | First-use menu issues | **Pass**: the fresh-card case was a script artifact | `X100T_M11_FRESH_CARD_SAVE_TRACE.md` |

## What remains for promotion

1. A Q-tile glyph that reads clearly for 5–16.
2. Emulated runs at sixteen for absence, duplicates, corrupt files, fallback, reload and all seven slots.

None is waived.
