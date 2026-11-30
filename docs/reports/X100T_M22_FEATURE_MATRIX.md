# X100T milestone 22: feature matrix

*X100T research and development by Bryce Joles.*

2026-11-12. Feature-by-feature X100T status + offline roadmap, from the fetched current-115 tracker. **No camera.** Data: `reports/m22-prov/fujimod_tracker.json`. An X70 pass is NEVER an X100T pass; no feature is complete without X100T-specific proof.

| Feature | Applies X100T | Status | Evidence | Offline plan | Blocker |
|---|---|---|---|---|---|
| fujimod | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| aspect-ratio | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| raw-teleconverter | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| surround-view | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| desqueeze | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| desqueeze-jpeg | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| jpeg-max | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| noise-reduction | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| framing-guideline | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| film-sims | Yes | EMULATOR_ONLY | 11 stock films swept + 6 added films render (X100T_FILM_*) | qualify to VERIFIED_OFFLINE with X100T-specific acceptance tests | — |
| card-films | Yes | EMULATOR_ONLY | 16 card films, full lifecycle (X100T_FILM_CARDS/FILM_EDITOR_CONTRACTS) | qualify to VERIFIED_OFFLINE with X100T-specific acceptance tests | — |
| multipass-curves | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| film-editor | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| film-grain | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| color-chrome | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| halation | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| light-leaks | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| film-borders | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| clarity | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| tone-curve | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| tone-steps | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| d-range-priority | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| highlight-meter | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| raw-view | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| f-log | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| raw-exposure | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| hdmi-rec | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | requires hardware I/O | physical |
| controls | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| menu-theme | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| overlay-opacity | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| menu-animations | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| menu-tap | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| focalized-ui | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| recipes | Yes | EMULATOR_ONLY | tone/DR/WB recipes, persistence (X100T_CUSTOM_SETTINGS) | qualify to VERIFIED_OFFLINE with X100T-specific acceptance tests | — |
| snap-focus | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| recipe-exif | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| hide-films | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| disposable | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| date-stamp | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| zone-focus | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| digital-focal-length | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| hud-layout | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| menu-order | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| pixel-map | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | requires hardware I/O | physical |
| usb-debug | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | requires hardware I/O | physical |
| bug-report | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| sd-volume-name | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| date-folders | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | UI/state/filesystem — implementable + emulator-testable offline | needs verified code region for on-camera use |
| software-nd | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| sd-boot-v2-runtime | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| sd-boot-v2-stage1-internal-flash-install | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| ota-update | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| internal-data-backup | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| startup-shutdown-screen | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |
| hardware-divide | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | requires hardware I/O | physical |
| live-view-speedups | Yes | NOT_IMPLEMENTED | no X100T-specific proof; upstream marks X100T FujiMod "Not yet" | analyze individually; define minimal offline data/test | no safe code region / feature absent in X100T |

## Offline roadmap (priority order)

1. **Qualify the 3 EMULATOR_ONLY features to VERIFIED_OFFLINE** (film-sims, card-films, recipes) — closest to done.
2. **UI/filesystem offline candidates** (16): aspect-ratio, controls, date-folders, date-stamp, framing-guideline, hide-films, highlight-meter, hud-layout, menu-animations, menu-order, menu-theme, noise-reduction, overlay-opacity, recipe-exif, sd-volume-name, snap-focus — implementable and emulator-testable without hardware; each individually verified (no subsystem inference).
3. **Remaining NOT_IMPLEMENTED** (33): analyze individually; several (film-editor, film-grain, color-chrome, halation) are larger and depend on a verified code region.
4. **Hardware-blocked** (hdmi-rec, pixel-map, usb-debug, hardware-divide): require physical I/O — out of offline scope.

**No feature is implemented in M22** (directive): this establishes the verified inventory and realistic order only. No existing emulator behavior (16 card films, C1–C7, recipes, ISO, effects) was changed.
