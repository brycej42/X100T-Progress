# X100T milestone 23: emulator feature validation

*X100T research and development by Bryce Joles.*

2026-11-12. The 3 EMULATOR_ONLY features, mapped to concrete emulator regression evidence. **No camera.** Data: `reports/m23-prov/tracker_diff.json`.

No new ad-hoc scripts were added (that would risk the no-feature-change rule); instead each EMULATOR_ONLY feature is tied to EXISTING passing emulator-tier regression tests, which is stronger standing evidence.

| Feature | Status | Emulator evidence (existing regression tiers) |
|---|---|---|
| film-sims | EMULATOR_ONLY | `test_film_menu`, `test_film_display_recipes`, `test_film_ui` — 11 stock + 6 added films render/select |
| card-films | EMULATOR_ONLY | `test_card_film_library`, `test_card_and_sweep` — 16-slot lifecycle (C1–C7, fallback, reload) |
| recipes | EMULATOR_ONLY | `test_recipe_groups`, `test_recipe_transactions`, `test_custom_settings` — tone/DR/WB persistence |

These remain **EMULATOR_ONLY**, never VERIFIED_OFFLINE: emulator success is not X100T-hardware proof. All other 53 current features stay NOT_IMPLEMENTED for X100T (no X100T-specific proof; upstream marks X100T FujiMod "Not yet"). Existing emulator behavior (16 card films, C1–C7, ISO, effects) is unchanged — confirmed by the full regression pass.
