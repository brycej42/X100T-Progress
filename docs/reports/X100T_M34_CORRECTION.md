# X100T milestone 34: corrections

*X100T research and development by Bryce Joles.*

2026-11-19. Continues the ledger (entries 1–36).

| # | Earlier claim | Correction | Evidence |
|---|---|---|---|
| 37 | M31 ledger: F16 and F19 both use `0x920974(3)` | F16 uses **`0x920974(2)`**, F19 uses `(3)` | strict r0 at 0x94e200 and 0x94e314 |
| 38 | M32–M33: F16/F19 destinations are "run-time" | They come from the **static firmware unit `section_table`**, loaded to 0x8A0000 at boot; now BOUNDED_STATIC_TABLE under stated assumptions | `X100T_M34_LOADER_TABLE.md` |
| 39 | M30–M33: the movie refusal is "warp geometry" | The geometry passes; the failing rule is that warp 0x30 and 0x48 must be zero (stock writes 0x40004 and 0x3E003E0) | `movie-warp/warp.json` |
| 40 | M33: hide-films rows "follow the current film" | Only on recall and load; after a direct pick, a hidden row lingers until the next recall | `test_known_hidden_row_lingers_after_a_direct_pick` |
| 41 | M33: "the recipe editor cannot name card films" | It can now, under the mod's own naming rule | `X100T_M34_CARD_FILM_RECIPES.md` |
| 42 | M33 handoff: the run readback is the current film | It is the **last recall**; the live film is the `fsim` field of a STATE row | Gate 1 runs |
| 43 | M33 audit text (10 items) | See `X100T_M34_BASELINE.md` | — |
| 44 | M34 brief: "insert a capability_reply in the emulator configuration" | Not possible on our pin: the option does not exist, and the Wi-Fi button has no checked input. Both come from FujiMod #378/#379 | `X100T_M34_UPSTREAM_AND_WIFI.md` |
| 45 | M34 brief: Gate 1 "Normal, C1–C7, etc." pickers | The four pickers are shooting menu, Fn, custom and Q. Fn and custom have no checked route (rows verified as data only) | `X100T_M34_PICKER_INTERACTION.md` |
