# X100T M65: RAW CONVERSION added films

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06.

**Status: IMPLEMENTED, EXPERIMENTAL EMULATOR VERIFIED.** Nine added films are offered and developed, explicitly and AS SHOT: 21 of 21 checks (`reports/m65-prov/checks/raw-matrix.json`).

- **Approved emulator: NOT EXERCISED.** It refuses the RAW CONVERSION screen (M62 `m62-r-explore`: `JPEG marker prefix is invalid`).
- **Inventory:** RAW CONVERSION additions moves from NOT IMPLEMENTED to EMULATOR PARTIAL, with its evidence recorded as experimental.
- Not verified on a camera.

The work is ours, from our own watches in experimental build 4. Ties' a private upstream change is still permission unknown and was not used. The picker step it reports (controller +0x11a) was confirmed independently (§1).

## 1. Stock contract (traced, build 4, stock and with the mod)

| Part | Address | What it does | Evidence |
|---|---|---|---|
| Picker node | 0xaa6b58 | setting 0x2d9; parent 0xab1e50 (key 2 FILM SIMULATION) | node dump, `m65-r-trace1` |
| Children / records | node +children, +records | keys 0–10 in order 0,1,2,3,4,5,6,8,7,9,10; records of 8 words (0, list glyph, 0, label, 0…) | `fx_menu.raw_conversion_choices` refuses any other shape |
| Controller step | 0x15eeb9c + 0x11a | 2 → 3 on opening the picker, 3 → 2 on commit (0x102cce4, 0x102cce8) | write watch |
| Commit | 0x1074668 (r0 setting, r1 key) | for 0x2d9 writes the conversion block 0xcbf34c: +8 color code (key 0→0, 1→5, 2→3, 3→8, 4→7, 5→6), +0x1c monochrome code (keys 6–10 → 6–10); keys ≥ 11 write nothing | `m65-r-trace4`, 61 code references to 0xcbf34c |
| Value lookup case | 0x108da38 (jump slot 0x108c7a8 of 0x108bc04) | conversion code → picker key; exit 0x108e2a4 | value table rows `[0x7ffffffe, 0x7ffffffe, code, 0x7ffffffe]` |
| Development | 0x1d2dfbc, which loads the code from offset 8 of its context | switch on code − 3 writes the film to 0x1926898 + 0x7cc (3→1, 5→3, 6→0xb, 7→0xc, 8→0xd, default 0); monochrome switch 0x1d2e05c on +0x1c | Velvia: film 3, DSCF0002.JPG 751,964 bytes (stock) |
| AS SHOT | 0x1074988 | copies a parsed-image block (0x1926898 + 0xec via 0x1cf688c) into the conversion block | `m65-b-aswatch1-3` |
| FilmMode map | 0x1d02660–0x1d02744 | MakerNote FilmMode → code: 0x000→0, 0x100→1, 0x110→2, 0x120→3, 0x130→4, 0x200→5, 0x500→6, 0x501→7, 0x600→8, default −1 (0x1d0273c `mvn r3, #0`; 0x1d02740 `str r3, [r8, #0xd0]`) | `m65-b-aswatch3` (writer pc 0x1d02740) |

Development does not write the shooting film word 0xca278c.

The film adapter selects by the native film value, so a developed film value ≥ 14 processes as that added film. An added film's MakerNote FilmMode is 0xf100 + film − 14 (`film_metadata`, `mod/x100t_film_processing.c`). Stock maps that to −1 and so develops PROVIA.

## 2. Implementation

**Picker** (`src/x100t_dev/fx_menu.py`, `raw_conversion_choices`):
- `RAW_FILMS = (14, 15, 16, 17, 18, 20, 21, 22, 23)` become keys 11–19: ETERNA, CLASSIC NEG., ETERNA BLEACH BYPASS, NOSTALGIC NEG., REALA ACE, ACROS, ACROS+Ye, ACROS+R and ACROS+G. Each record takes the film's picker icon and label. Each value row carries `0x100 | film`.
- The function refuses a stock list, record set or value table of any other shape.
- `TABLE['raw']` holds the films at STATE + 0x17a0 (24 words; words 16–21 are the report).

**Hooks:** four, each displacing a checked stock word. `still_effects.py` refuses to install if any word differs.

| Site | Stock word | Entry | Effect |
|---|---|---|---|
| 0x1074668 | 0xe92d4878 | `x100t_raw_commit_entry` → `x100t_raw_commit` | key ≥ 11 listed: +8 = 0x100 \| film, +0x1c = 0; every other commit runs stock's routine |
| 0x1d2dfbc | 0xe5943008 | `x100t_raw_develop_entry` | code >> 8 == 1: film = code & 0xff at 0x1926898 + 0x7cc, then stock's monochrome switch |
| 0x108c7a8 (slot) | 0x108da38 | `x100t_raw_value_entry` → `x100t_raw_key` | code >> 8 == 1: the film's key; else stock's case |
| 0x1d0273c | 0xe3e03000 | `x100t_raw_tag_entry` → `x100t_raw_tag` | FilmMode 0xf100–0xf1ff of a listed film: 0x100 \| film; else −1 as stock |

**Correction found by the matrix:** the first develop and value entries tested bit 0x100. Stock's AS SHOT code for an unknown film is −1 (0xffffffff), which has that bit set, so `m65-b-asshot` developed film 0xff, which fell back to PROVIA. The tests are now `(code >> 8) == 1`. The tag hook then gives AS SHOT the added film's code.

Hidden Neutral (19) and the card films (24+) are not offered: their FilmMode answers −1, as stock's.

MONOCHROMATIC COLOR is not a conversion parameter. An ACROS conversion takes no monochrome code (+0x1c = 0).

## 3. Verification (experimental build 4, plan `reports/m65-prov/plan-m65b`, runtime correction installed)

**The nine steps for ETERNA** (`m65-b-eterna`, `m65-b-shot-14`, `m65-b-conv-14`):
1. It appears in the picker after SEPIA (s33).
2. Its label is ETERNA/CINEMA, with its picker icon (s33).
3. MENU/OK stores 0x10e (commit report: one commit, key 11).
4. The parent RAW CONVERSION page returns with FILM SIMULATION selected (s39).
5. The block keeps 0x10e through Q.
6. A valid 4896×3264 JPEG is written.
7. The JPEG is **pixel-identical to the camera's own ETERNA shot**. PROVIA and Velvia differ: mean absolute 0.85 and 5.9 on the bars scene.
8. The RAF is unchanged (`433a3fea…`, every run).
9. The shooting film stays 0 (0xca278c).

Run `reports/m65_tools/raw_matrix.py check` over 21 runs on the reference film scene (`test_chart.film_scene`, scale 0.67, as a BMP picture):

| Run | What | Result |
|---|---|---|
| `conv-F` × 9 | PROVIA shot, F picked, MENU/OK, Q | commit 0x100\|F; one commit (key 11 + index), one development of F; JPEG pixel-identical to the camera's F shot; FilmMode 0xf100+F−14; RAF unchanged; shooting film 0 |
| `shot-F` × 9 | F shot, conversion AS SHOT | AS SHOT code 0x100\|F; one development of F; JPEG pixel-identical to the shot; FilmMode equal; five FilmMode lookups answered (stock parses the shot five times between playback and development) |
| `cancel` | ETERNA highlighted, BACK, Q | code stays 0; no commit, no development by the mod; JPEG pixel-identical to PROVIA |
| `back` | ETERNA committed, BACK out of RAW CONVERSION | no development; no new file; shooting film 0 |
| `power` | ETERNA conversion, power cycle (`PO`), ETERNA conversion of the same RAF | the second JPEG (DSCF0003) is pixel-identical to the ETERNA shot; RAF unchanged |

**Controls with the mod** (`m65-b-provia`, `m65-b-velvia`): stock codes run stock's cases. The mod's counters stay 0. Velvia is 751,964 bytes, as stock.

**Execution counts:** one commit and one development per conversion (report words 16 and 18). Whether the mod's still pass runs during a conversion was not measured here. The approved regression's M58 single-execution tests pass unchanged (`TEST_RESULTS.md`).

**WB during development:** not changed by the mod; the WHITE BALANCE row and its parameter (+0xc) are stock's. A WB-changed added-film conversion was not run (NOT EXERCISED).

## 4. Limits

- Approved emulator: NOT EXERCISED (refused screen).
- Card films and hidden Neutral are not offered.
- Not camera verified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
