# X100T milestone 12: sixteen-film lifecycle

*FujiMod, its card film rules and native recipes by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Emulator only, sixteen-film build (`X100T_FILM_CARDS=16`). Runner `reports/m12_life.py`; photo comparison `reports/m12_life_compare.py` → `reports/m12-life/compare.json`. Cards in `reports/native-recipes/m12/`.

**Execution class: checkpoint-restored.** Every run captures and immediately restores the board every two steps (digest-checked), because uninterrupted runs of this length hit the emulator host defect (`X100T_M12_HOST_CRASH_INVESTIGATION.md`). These runs validate guest behavior only.

## Card

`life16.json`: sixteen films `200L00.JSN` … `215L15.JSN` (IDs 200–215 → values 24–39). Even IDs carry the "BAR NEG" content, odd IDs "SWAPPED", and 215 a third distinct film ("SKIPS A SLOT"). `SETTINGS.JSN` binds native recipes: C6 → `HIGH.JSN` (film `215L15.JSN`), C7 → `LOW.JSN` (film `203L03.JSN`).

Variants: `life16-gone.json` (205 and 215 removed), `life16-replaced.json` (215 holds the 200 content), `life16-corrupt.json` (215 truncated JSON), `bad16.json` (directory faults, see `X100T_M12_DIRECTORY_QUALIFICATION.md`), `empty16.json` (empty `FILMS`).

## Scenarios (VERIFIED THROUGH EMULATION)

| Run | Card / media | Steps → film value read back | Valid mask | Result |
|---|---|---|---|---|
| `l-save` | `life16` on clean media | assign 24→C1, 29→C2, 39→C3, 0 (Provia)→C4, 14→C5; power off through stock (`--save`) | `0xffff` | Saved NAND and card kept for the next runs |
| `l-boot` | `life16` on `l-save` media (cold boot) | C1=24, C2=29, C3=39, C4=0, C5=14, C6=39 (recipe HIGH, film set 39), C7=27 (recipe LOW, film set 27), C3=39, C1=24, built-in 20, C3=39, shot | `0xffff` | **All seven slots recall**; shot = `cf-203` reference, 0 px |
| `l-gone` | `life16-gone` on `l-save` media | C3=0, C2=0, C1=24, C6=13 (film set 0), C3=0, shot | `0x7fdf` | Missing 205 and 215 fall back to Provia (0); recipe HIGH, whose film is missing, is not applied; shot = `cf-provia`, 0 px |
| `l-back` | `life16` on `l-gone`'s saved media | C3=39, C2=29, C6=39 (film set 39), C3=39, shot | `0xffff` | **Restoring the files restores the slots**: the stored IDs survived the fallback; shot = `cf-203`, 0 px |
| `l-replaced` | `life16-replaced` on `l-save` media | C3=39, shot | `0xffff` | New 215 content used, no stale copy; shot = `cf-200`, 0 px |
| `l-corrupt` | `life16-corrupt` on `l-save` media | C3=0, shot | `0x7fff` | Corrupt 215 rejected, Provia fallback; shot = `cf-provia`, 0 px |
| `l-reload` | `life16`, clean media | 5 reloads (loads 2→6, mask `0xffff`, same 16 names each time), film 39, shot | `0xffff` | No stale reference after reloads; shot = `cf-203`, 0 px |
| `l-bad2` | `bad16`, clean media | film 24, shot, film 38, shot | `0x7f81` (claimed `0xffff`, duplicated `0x8060`) | Duplicated IDs excluded; shots = `cf-200` and `cf-201`, 0 px each |
| `l-empty` | `empty16`, clean media | film 0 | `0x0000` | No card films; stock films only |
| `l-bad` | `bad16` | film 39 | | **Script error, not a camera result**: film 39 (ID 215) is correctly not offered because 215 is duplicated; the runner's `list.index` failed. Rerun as `l-bad2` |

Valid mask: the mod's `card_valid` word, bit n = ID 200+n loaded and usable (`life.json`). The directory's `claimed` and `duplicated` words are in `life.json` → `directory`. In `l-corrupt`, 215 is claimed (`0xffff`) but not valid (`0x7fff`); in `l-bad2` the valid films are 200 and 207–214.

## Notes

- C6 in `l-gone` reads 13 with film set 0: the recipe could not be applied, and the slot shows the stock-stored film for C6 on that media (INFERRED: 13 is what C6 held on the base NAND, since `l-save` assigned C1–C5 only).
- The `cf-*` references are milestone 10/11 single-film shots with the same content (`cf-200` BAR NEG, `cf-201` and `cf-203` per-content, `cf-provia` stock). A 0 px result means the decoded JPEG is identical.
- The comparison script first reported 41.8 M differing pixels for `l-bad2`'s second shot: it compared the card's first photo again. Fixed to take each step's newest photo; result 0 px. Recorded as a corrected tool error.

## Coverage against the milestone's list

| Requirement | Covered by |
|---|---|
| Every ID 200→24 … 215→39 | Milestone 11 `st-forward`/`st-reverse` (32 of 32); this milestone's 16 Q and surface renders select every film |
| C1–C7 | `l-save` + `l-boot` (C1–C5 stored, C6–C7 recipes) |
| Missing-film fallback and restore, including 215 | `l-gone`, `l-back` |
| Corrupt and duplicate files | `l-corrupt`, `l-bad2` |
| Reload lifetime | `l-reload` |
| Cold boot | `l-boot`, `l-back` (both start from saved media) |
