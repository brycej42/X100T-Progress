# X100T M46: stock interface verification (2026-11-29)

Emulator screenshots, 720 × 480 panel; sheets in `reports/m46-prov/images/`, single panels in `reports/m46-prov/final-ui/`.

| Screen | What it shows | Sheet |
|---|---|---|
| SHOOTING 1–5 | stock rows and values; SHOOTING 5 is stock again (RED EYE REMOVAL … WIRELESS COMMUNICATION) | `tabs-and-column.png` |
| SHOOTING 6 | one row, FILM EFFECTS, with its icon | `tabs-and-column.png` |
| Tab column | six SHOOTING tabs; the tab-6 icon in each state; selected highlight | `tabs-and-column.png`, `tab6-icons.png` |
| SETUP 1–3 | stock; on SETUP 3 the column shows SHOOTING 2–6 and SETUP 1–3, and returns when the cursor leaves | `tabs-and-column.png` |
| PLAYBACK 1–3 and SETUP | stock; no SHOOTING tab appears | `playback-unchanged.png` |
| FILM EFFECTS page | title with icon; GRAIN EFFECT ▸, HALATION EFFECT ▸, COLOR CHROME EFFECT and FX BLUE with right-aligned values | `film-effects-pages.png` |
| GRAIN EFFECT page | ROUGHNESS, SIZE with current values; stock choice lists | `film-effects-pages.png` |
| HALATION EFFECT page | STRENGTH, COLOR; COLOR list WARM, NEUTRAL, RED | `film-effects-pages.png` |
| After cold boot | every page shows the loaded values | `cold-boot-values.png` |
| Cancel | a moved list closed by BACK leaves the value | `cancel.png` |

**Matching stock:**
- titles use MOVIE SET-UP's title metrics and the row-icon drawer;
- value rows are MOVIE SET-UP's own row type, with stock's arrows, highlight and choice list;
- values end within 1–2 px of stock's AUTO edge.

**Differences from stock:**
- Our texts are glyph strings, not pre-rendered language bitmaps, so letterforms are slightly narrower (as in M44–M45). A full match needs bitmaps in the language bank, which sits beside the unverified candidate region; not proposed.
- Stock's nested AF page has no title icon; ours have the grain and halation icons, matching the FILM EFFECTS row.
- The tab window follows the cursor, so SETUP 3 is in view only while selected. Stock has no nine-tab column to compare against.
