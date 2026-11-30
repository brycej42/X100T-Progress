# X100T milestone 40: FujiMod 0.2.0 parity update

*X100T research and development by Bryce Joles.*

2026-11-28. The M39 inventory (56 features) with M40's changes: `reports/m40-prov/parity/fujimod_020_inventory_m40.generated.{json,md}`, from `reports/m40_tools/parity_m40.py`. M39's facts file is unchanged.

| X100T state | M39 | M40 |
|---|---|---|
| Host implemented | 4 | **5**: + GRAIN EFFECT (original host grain) |
| Emulator implemented | 2 | 2 |
| Host and emulator | 3 | 3 (the recipe library now has a browser and editor) |
| Blocked | 13 | 13 |
| Not implemented | 34 | 33 |
| Camera ready | 0 | 0 |

## What upstream changes in the plan (`X100T_M40_UPSTREAM_RECONCILIATION.md`)

- **Upstream has the X100T base** in a private upstream change: 15 mods, SD boot v1 and v2 reported on hardware, the NAND installer. This project stops planning its own installation path.
- **Upstream's X100T lacks** film simulations, card films, hide films, recipes, recipe EXIF, the film editor and the still passes. These are blocked on symbols and fields that **this project has located**, packaged in `reports/m40-prov/x100t_film_lib_facts.json` (seven `lib/films` symbols) plus three still-plane fields.
- **Accurate X100VI films** (a private upstream change) are upstream's work, and the branch carries an X100T calibration. We should not build our own; the route is upstream porting a private upstream change to the X100T once `lib/films` and `lib/still-passes` are unblocked.

## Next feature priority

1. Our X100T `lib/films` facts as a contribution (your decision to send them).
2. The two missing still-pass fields (`still_raf_preview_width`, `still_timer_reload`), measured in our emulator. That completes the second blocker.
3. Host features only where upstream has nothing comparable for the X100T.
