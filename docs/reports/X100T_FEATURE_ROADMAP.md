# X100T feature completion roadmap

*X100T research and development by Bryce Joles.*

2026-11-12 (M23). Features by offline tractability, from the fetched current-115 tracker. **No feature is implemented in M23** — this is the inventory and order. An X70 pass is never an X100T pass; nothing is VERIFIED_OFFLINE. **No code was pushed into Jake's firmware.** **No camera.**

## Category 1 — trivially emulator-only (UI/settings/filesystem), implementable+testable offline
10: date-folders, date-stamp, hide-films, hud-layout, menu-animations, menu-order, menu-theme, overlay-opacity, recipe-exif, sd-volume-name

## Category 2 — partially offline (need mapping work, no hardware writes)
26: aspect-ratio, card-films, clarity, color-chrome, controls, d-range-priority, digital-focal-length, film-borders, film-editor, film-grain, film-sims, focalized-ui, framing-guideline, halation, highlight-meter, light-leaks, multipass-curves, noise-reduction, raw-exposure, raw-view, recipes, snap-focus, software-nd, tone-curve, tone-steps, zone-focus

## Category 3 — hardware-dependent (BLOCKED)
15: desqueeze, desqueeze-jpeg, f-log, hardware-divide, hdmi-rec, internal-data-backup, jpeg-max, live-view-speedups, ota-update, pixel-map, sd-boot-v2-runtime, sd-boot-v2-stage1-internal-flash-install, startup-shutdown-screen, surround-view, usb-debug

## Other (assess individually)
5: bug-report, disposable, fujimod, menu-tap, raw-teleconverter

## Recommended order (offline only)

1. **Qualify the 3 already-EMULATOR_ONLY features** (film-sims, card-films, recipes) to a documented X100T-specific acceptance level.
2. **1–2 Category-1 high-value features by analysis/plan** (e.g. menu-theme, overlay-opacity): reuse X70 code paths, emulator-test only. Per directive, prefer a written plan over real code; any code goes to a separate guarded branch, never Jake's firmware, never assumed hardware-safe.
3. **Category-2 mapping**: start with low-risk (Film Editor menu reachability without saving real profiles; confirm C1–C7 persistence), defer complex ones (snap-focus key routing).
4. **Category-3**: documented as BLOCKED; list the hardware evidence/gates each needs (see X100T_M23_NEXT or M22_NEXT_MILESTONE).

No existing feature is disabled; the full regression (16 card films, C1–C7, recipes, ISO, effects) still passes.
