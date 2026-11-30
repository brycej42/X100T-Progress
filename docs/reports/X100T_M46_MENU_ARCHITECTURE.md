# X100T M46: native menu architecture (2026-11-29)

Emulator only. Runtime: fork `bd5b709e…` plus `code_buffer_commit` `1df1d8e8…`. Every change below is a word the
installer writes only after checking the stock word at that address (the boot installer also waits until the stock word is
present); all addresses are X100T 1.11. Sources: `src/x100t_dev/fx_menu.py` (plan), `src/x100t_dev/still_effects.py`
(install), `mod/x100t_fx_settings.c` and `mod/x100t_still_entry.S` (runtime). Evidence: `reports/m46-prov/`.

## 1. A genuine sixth SHOOTING tab

| Layer | Stock fact | M46 change |
|---|---|---|
| Registry | tab node `0xa9f698`, keys `0xca`–`0xce` SHOOTING, `0xcf`–`0xd1` PLAYBACK, `0xd2`–`0xd4` SETUP | entry `(0xd7, SHOOTING)` after the fifth SHOOTING entry, in copied children and records |
| Availability | setting 5 is case 0 of row-state `0x10857a0`; per-key table `0x10864ec`; key `0xd7` has only the default case (`0x1086850`) and is used by no setting-5 node | `0x10864ec + 4·0xd7` → SHOOTING 3–5's handler `0x10868a0` (shown only in the shooting menu) |
| Column count | drawer `0x19ecdc0`: `movne r3, #5` (`0x19ecde8`) and `movne r0, #5` (`0x19ecdfc`) | 5 → 6 |
| Column icons | each tab is one call of `0x19aaab0` (column, row, icon): SHOOTING at `0x19ecf50`, SETUP at `0x19ed008`; icon records (selected, normal, disabled) at `0x1c87388`, three column themes | both calls go through the mod (thunks pass stock's count from `[fp, #-0xa8]`) |
| Scrolling | eight fixed slots, grid rows 3–17 | with nine tabs the window moves one slot down while the cursor is on SETUP 3, the only tab outside the first eight; every other count (1, PLAYBACK's 3) is stock |

**Tab 6 icon, from stock artwork only.** Stock has no SHOOTING-6 bitmap (names `ICO_TAB_*_REC_1`–`_5` from the name
chain in `0x8b5cd0`). Every tab-5 icon's numeral path is the standalone digit `0x7a5` moved by (50, −42), or scaled 1.2 in
the selected style (fit residual ≤ 0.0012 for all eight variants). The tab-6 icons are the tab-5 icons with that path's
geometry replaced by stock digit `0x7a6` under the same fitted transform; paints, flags and all other paths are unchanged
(`reports/m46-prov/images/tab6-icons.png`). Six icons: selected and normal for each column theme (`0x18397f0`).

## 2. FILM EFFECTS: stock pages

**How stock opens a page.** A page is a node with its own *menu group*. The enter routine `0xf5a024` loads the page
root from `GROUP_ROOTS[group]` (`0xb5929c`, 14 references, all in the menu manager). A clone that kept MOVIE SET-UP's
group `0x1e` opened stock's MOVIE SET-UP (run m46-pages2).

**Group choice.** Groups `0x2e` (FILM EFFECTS), `0x2f` (GRAIN EFFECT) and `0x29` (HALATION EFFECT):
- their `GROUP_ROOTS` slots are 0;
- they lie in the shooting-side cursor range (the reset loop `0x8a0f84` covers groups 1–`0x2f`);
- the menu code compares against them least (`0x2e`: 1, `0x2f`: 2 bounds checks, `0x29`: 4). Stock's group-specific branches decorate particular stock settings only.

The slot is 0 in stock, so the write also waits for MOVIE SET-UP's own root (a new `guard` on `FilmMenu.change`).

**Nodes.** Pages are clones of MOVIE SET-UP (`0xa86460`); value rows are clones of its value row `0xaa9aa0`. Word 0 is the page's group. Word 6 is 1 on nested pages, as on stock's nested AF page `0xa90908`. Page settings get their own range, `0x3f0`–`0x3f2`, clear of the persisted effect values `0x3e0`–`0x3e7`, which are unchanged.

**What stock does per group or per page setting, and what M46 supplies:**

| Stock mechanism | Stock code | M46 |
|---|---|---|
| Page title: switch on group | `0x19eddf0`, cases from `0xa`; each calls title drawer `0x19e2a8c` | our groups' cases → `x100t_page_title_entry` (stock's drawer, our title text); the drawer's grid draw (`0x19e2af4`) goes through the row-icon drawer, so the title has its icon |
| Page screen: switch on group | `0x106fd8c`; group `0x2e` → screen `0x41c`; `0x2f` had none, `0x29` an unrelated screen | our groups take `0x2e`'s case |
| Screen's drawn group | screen `0x41c` callback `0x19d7f0c`: `mov r0, #0x2e` → page-screen draw `0x19e6b98` | `0x19d7f14` → `x100t_fx_page_screen_group`: the current node's group when it is ours, else `0x2e` |
| OK: open or return | handler chosen per page setting; MOVIE SET-UP's (`0xfde3d8`) and AF's (`0xfdd440`) send open (`0x10`); an unknown setting gets the generic handler, which sends return (`0x11`) | `0xfdd3c8` → `x100t_ok_entry`: on our page roots, continue at the generic handler's own open sequence (`0xfdd360`); in an open choice list stock's return confirms |
| Row value of a page row | page drawer looks up `record[translate(setting)][0]` (`0x19ead6c` → `0xf5a6a4`); stock suppresses its nested rows per setting (`0x19f8750`) | `x100t_fx_page_value`: no text for page settings |
| Setting → child key | `0x108e2b0`; every stock page setting (`0x17d`, `0x21f`, `0x220`) shares one case | `x100t_fx_page_translate`: the page's first child key in modes 1/`0x10`, else END |

**Failure modes found and fixed in order** (runs kept in `reports/m46-prov/diag/`):
1. Stock page opened instead of ours: group.
2. Wrong title (FLASH SET-UP): title switch.
3. Dead input on the page: page cursor came from the persisted parent slot.
4. Overlapping labels: page value.
5. EXE went back: OK handler.
6. Blank nested page: page screen and its group.
7. Choice lists returned to the parent: open on page roots only.

## 3. Values

**Right alignment.** Stock positions supplementary texts at their metric x (halign 4 → `0x1c78a54`, first halfword of the entry's 10 metric bytes). Ours copied MOVIE SET-UP's value metrics, so every value started at screen x 519.

Each value text's metric x is now shifted so its rendered right edge lands on stock's page value edge, x 651 (MOVIE ISO "AUTO", x 558–651):
- rendered edges were measured from panels and recorded in `src/x100t_dev/fx_value_extents.json`;
- metric x is in 640-wide layout units on the 720-wide panel (measured: layout 79/60/59/40/20 moved 88/67/66/45/22 px, floor ×9/8);
- result: every value ends at x 652–653 (`reports/m46-prov/results.json`), within subpixel antialiasing of stock.

**Order.** HALATION COLOR shows WARM, NEUTRAL, RED; the stored values (WARM 0, RED 1, NEUTRAL 2) are unchanged.

**Current values on every page,** after selection, cancel and cold boot (§4).

## 4. Verification (default build, no experiment switches)

| Check | Result |
|---|---|
| Stock SHOOTING 1–5, SETUP 1–3, PLAYBACK 1–3 + SETUP | unchanged; SHOOTING 5 restored (ends at WIRELESS COMMUNICATION) |
| Column | six SHOOTING tabs, tab-6 icon and highlight, scrolling at SETUP 3 and back |
| FILM EFFECTS → GRAIN, HALATION pages, choice lists, BACK at every level, EXIT | works |
| All six values set through the pages ([2, 1, 2, 1, 1, 2]) and saved | 6 saves, status 0, normal power-off |
| JPEG against M44's `persist-a` (same values set through M44's rows) | **0 differing pixels** (3 EXIF time bytes differ) |
| Cold boot from that card, no menu use | values loaded, 0 saves, shot 0 differing pixels; pages show the loaded values |
| Cancel (move in a list, BACK) | values 0, 0 saves |

Not exercised in M46: C1–C7 recall through the pages (the settings are the same IDs M43–M44 verified), stock SETUP
RESET (our values are not stock settings), movie and Wi-Fi.

## 5. RECIPES

No native recipe route exists on the X100T (recipes are C1–C7 and host tools), so no RECIPES page is shown.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
