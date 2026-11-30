# X100T film icons, descriptions and language

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Emulator only. Screens: `reports/film-final/sheet-picker.png`, `sheet-surfaces.png`.

All added films show their own icon, name and description through stock's native menu code, in English.

## Surfaces

| Surface | Icon | Name | Description | Selection |
|---|---|---|---|---|
| Shooting picker | Yes | Yes | Yes | Yes |
| Fn picker | Yes | Yes | Yes | Yes; photo shot on ACROS |
| Custom settings | Yes | Yes, value reads "ACROS" | Yes | Yes |
| Bracket lists | No: stock's glyphs are camera-font characters, none exist for added films | Yes | Not used by stock | Yes, slot stores 20 |
| Q screen | Yes, 80×48 tiles | Not used by stock | Not used by stock | Yes, with a provisional dial (`X100T_BRACKET_REPORT.md`) |
| RAW conversion | **Not tested** | | | |

## Names and descriptions

| Value | Name | Description |
|---|---|---|
Names follow the X100VI manual and catalog. Descriptions are read at run time from the X100VI 1.31 language catalog, so the wording is Fujifilm's and is not stored in our source. Stock's 11 descriptions are unchanged.

| Value | Name | X100VI resource |
|---|---|---|
| 14 | ETERNA/CINEMA | `0x8de` |
| 15 | CLASSIC Neg. | `0xb28` |
| 16 | ETERNA BLEACH BYPASS | `0xbe9` |
| 17 | NOSTALGIC Neg. | `0xd38` |
| 18 | REALA ACE | `0x11b5` |
| 20 | ACROS | `0x32c` |
| 21 | ACROS+Ye FILTER | `0x32d` |
| 22 | ACROS+R FILTER | `0x32e` |
| 23 | ACROS+G FILTER | `0x32f` |

The catalog draws ACROS and ETERNA with font glyphs (`0xf2ef`, `0xf369`), so these two names are spelled out as the manual prints them. One trailing space in resource `0xbe9` is removed.

## Accuracy limits

These stay out of the menu. A Fujifilm name is not a claim of equivalence: none of these films is an exact X100VI rendering, and none is "Calibrated for X100T".

| Film | Limit |
|---|---|
| ETERNA/CINEMA | X100VI recipe on X100T's pipeline |
| CLASSIC Neg. | Jake's X70 calibration adapted for X100T. RGB tone curves omitted |
| ETERNA BLEACH BYPASS | Approximate. Color correction omitted |
| NOSTALGIC Neg. | Approximate. RGB tone curves and color correction omitted |
| REALA ACE | Approximate. Selective color correction omitted |
| ACROS and filters | Tone approximation only. ACROS grain omitted, so the catalog's fine-grain character is not reproduced |

Jake's source labels and captions, with their disclosures, stay in `film_assets.manifest`. No advanced information screen exists.

## Image-quality controls

GRAIN EFFECT (ROUGHNESS OFF/WEAK/STRONG, SIZE SMALL/LARGE), COLOR CHROME EFFECT and COLOR CHROME FX BLUE (OFF/WEAK/STRONG) are separate items from FILM SIMULATION on X100VI. **None is shown on X100T yet.** Color Chrome and FX Blue now run as emulated ARM at the seam (`X100T_JPEG_SEAM.md`) and so does grain on CPU0 (`X100T_GRAIN_ARM.md`), with fixed test settings, but none has a setting, persistence or menu. They appear only after each is integrated and verified.

## Picker order

PROVIA, Velvia, ASTIA, Classic Chrome, PRO Neg. Hi, PRO Neg. Std, ETERNA/CINEMA, CLASSIC Neg., ETERNA BLEACH BYPASS, NOSTALGIC Neg., REALA ACE, ACROS, +Ye, +R, +G, Monochrome, +Ye, +R, +G, Sepia. All seven pickers use it.

## Neutral

Value 19 and every table entry remain, with no picker row. `film_assets.EDITOR_ONLY` is where future editor-only profiles go.

- **Verified under emulation:** a saved Neutral selection boots, stays at 19, and shoots.
- **Display limit:** with no row, stock shows PROVIA's icon and opens the picker on PROVIA while Neutral stays active. Picking any film replaces it.
- A saved Neutral **bracket slot** was not tested.

Hiding Neutral also resolves the empty description panel, since no visible film lacks a description.

## ACROS icons

Official X100VI artwork, identified by outline: picker `0xb88`, `0xb8b`, `0xb8e`, `0xb91`; Q `0xaab`–`0xaae`.

## Classic Negative

| Finding | Grade |
|---|---|
| Native enum 15 uses `calibrated_films.json` exactly: matrix, chroma, segments, points | Verified |
| After native selection and cold boot, all 30 film words match the prediction | Verified under emulation |
| Photos carry FilmMode `0xf101` | Verified under emulation |
| All six stock films match X70 recordings 30 of 30 words at Color +2 | Verified at the film stage |
| The "10% chroma difference" | **Not a body difference.** The X70 recording used Color +2 (141/128). Jake's notes say so, and Color 0 values are the same |
| Sensor, white balance and everything before the film stage match | **Unknown** |

**Decision: calibration unchanged.** No evidence supports changing it. It stays "adapted", not "calibrated for X100T", and it is no evidence of exact X100VI rendering. Its RGB tone-curve limit remains.

## English

| Question | Answer | Grade |
|---|---|---|
| Why Japanese | A fresh first start opens `START MENU` with 日本語 highlighted, and my setup tool pressed OK | Verified under emulation |
| Firmware default, region or saved | Untouched default in the emulated first start. Whether a retail camera defaults this way is Unknown. No region setting was involved in these runs | Inferred |
| Jake's X70 | That configuration requests `language: en`; X100T's has no such request | Verified |
| Fix | Native `言語/LANG.` menu, 12 rows up from 日本語 to ENGLISH, then a clean shutdown | Verified under emulation |
| Persistence | Cold restarts from the saved media show English | Verified under emulation |

Base media: `reports/film-ui/lang/english3`. No language resources were changed, and Turkish, Japanese and English all rendered.

## Open

- **Host crash.** Native access violation inside `board.run`, with no stock refusal. Controls, no adapter, `reports/crash/`:

  | Case | Result |
  |---|---|
  | English, 10 menu rounds | Pass |
  | English, 10 shots | Pass |
  | Japanese, 10 menu and shot rounds | Pass |
  | English, single film then shots (Mono, +Ye, +R) | Pass |
  | English, menu and shots | **Crash during the round 6 shot, just after instruction 28,254,000,000** |
  | Same with no screenshots | **Same point** |

  So it is deterministic, needs English plus mixed menu and shot use, and involves neither the adapter, a particular film, nor scanout. Cause unknown.

  The last device traffic before it is routine: repeated writes to `0xfff8800c` from PC `0x91a078` (`reports/crash/en-trail/trail.json`), so nothing points at a device yet. Next step: a debug build of the native emulator under a host debugger.
- **Comparison with X70:** `reports/film-ui/x70-comparison.png` predates these names. Panel layout and glyph strip match closely.

## Artwork rights

Icon artwork is Fujifilm's, from the X100VI 1.31 update, and Neutral's is Jake's derivative. It is extracted locally at run time, as in Jake's design, and must not be published.
