# X100T milestone 21: feature completion roadmap (Gate / priority 4)

*X100T research and development by Bryce Joles.*

2026-11-12. The inventory and realistic offline order — NOT an attempt to implement features. **No camera.** Data: `reports/m21-prov/feature_roadmap.json`.

## Inventory buckets (legacy-71)

| Bucket | Count | Items |
|---|---|---|
| Verified with X100T-specific offline evidence | **0** | — (nothing promoted) |
| Working in the X100T emulator (EMULATOR_ONLY) | 3 | film-sims, card-films, recipes |
| Partially implemented | 0 | (none declared; partials are tracked as NOT_IMPLEMENTED with located evidence) |
| Not implemented | 24 | aspect-ratio, noise-reduction, framing-guideline, film-editor, controls, menu-theme, snap-focus, sd-volume-name, date-folders, af, surround-view, desqueeze(+jpeg), jpeg-max, highlight-meter, raw-view, f-log, raw-exposure, hdmi-rec, overlay-opacity, menu-tap, af-scene-capture, bug-report, fujimod |
| Unknown / unsupported | 24 | static (S01–S11) checkpoints pending X100T acceptance tests |
| Blocked by physical safety | 19 | all camera (C*) + distribution (D*) + E14/E15/usb-debug |

## Realistic offline backlog (X100T-applicable, no hardware), prioritized

1. **Harden the 3 EMULATOR_ONLY features to VERIFIED_OFFLINE** with per-feature X100T-specific acceptance tests (film-sims, card-films, recipes) — closest to done.
2. **UI/state features with located evidence:** controls (continuous flag located), noise-reduction (registers located, pixel model missing), aspect-ratio, framing-guideline, menu-theme.
3. **Filesystem features:** sd-volume-name, date-folders (image-model tests, no hardware).
4. **film-editor** — larger: needs the lib/menu port + a verified code region; dependency-heavy.
5. Remaining TBD-applicability features assessed individually before scheduling.

Camera (C*) and distribution (D*) items are **BLOCKED_PHYSICAL** and out of offline scope. M21 establishes this order; it does not implement features.
