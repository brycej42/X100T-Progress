# X100T M45: stock menu architecture (2026-11-28)

**Status: the three M44 menu defects are diagnosed but not yet fixed.** Bryce chose the scalable route: a genuine sixth SHOOTING tab through stock's own tab handling. That needs more than M45, so it is the dedicated **M46 menu-architecture milestone**. This report holds the evidence and the plan. No overflow row was added to and no stock row was moved in any delivered configuration; the four M44 effect rows remain as M44 left them until M46 replaces them.

All screenshots are actual emulator output (`reports/custom-run/m45-*`, plus `m44-menu-screens`). The stock menus without our mod are in `m45-tab-watch/`.

## 1. Stock structure (firmware facts)

| Item | Finding | Evidence |
|---|---|---|
| Node format (44 bytes) | word 0 kind (`0x1` choice list, `0x1e` full-page submenu row, `0x2a`/`0x20` other submenus), word 2 setting, word 3 rows per page, word 7 parent, words 8–9 children and records | node dumps; MOVIE SET-UP `0xa86460`, NOISE REDUCTION `0xaad404` |
| Root menus | SHOOTING `0xaadd4c` **35 rows** (5 × 7), SETUP `0xaa1f7c` **21 rows** (3 × 7), PLAYBACK `0xa853b0` 17 rows | child lists |
| **Tab registry** | node `0xa9f698`, setting 5: one child per tab. Keys `0xca`–`0xce` → SHOOTING, `0xcf`–`0xd1` → PLAYBACK, `0xd2`–`0xd4` → SETUP. Only each menu's first tab has an icon record | dump |
| Tab visibility | the menu manager (state `0xc8c0e0`, routines `0xf5ad68`, `0xf5bef0`) counts tabs by asking stock's row-state function `0x10857a0` about (setting 5, key). PLAYBACK keys are hidden in shooting mode this way | read-only watch of the registry while switching tabs (`m45-tab-watch`): readers `0xf5ada4`, `0xf5afac`, `0xf5c040`, node walker `0x8a0e2c` |
| Why SHOOTING overflowed | 35 stock rows fill 5 tabs; a 36th row makes a sixth page with no registered tab, so no tab is highlighted | M44 screenshots |

## 2. Experiments (each kept as evidence)

| Experiment | Result |
|---|---|
| SHOOTING node word 2 from 5 to 6 (`m45-menu-pages6b`; first attempt void: my drive assumed rows that moved) | no sixth tab; RIGHT from SHOOTING 5 wraps to SHOOTING 1. **Rejected**: word 2 is not a tab count |
| A registry entry `(0xd5, SHOOTING)` after `0xce` (`m45-menu-tab6`) | accepted but **not shown**: the column still shows SHOOTING 1–5 and SETUP 1–3 |
| Value text beginning with stock's `0x003f` code (`m45-menu-prefix`) | renders as "?". **Rejected**: `0x003f` is a placeholder character in stock's own strings |

## 3. Diagnoses

**Tabs.** The registry is data, but visibility comes from the availability lookup for setting 5. A new key needs an availability row, and the existing film installer already extends availability tables. `0xd5` also appears as a constant in other UI code, so M46 must pick a key that collides with nothing. The eight-slot column needs scrolling for a ninth tab; the ▲▼ marks beside the selected tab suggest stock's column can move, but this is not yet shown. **Feasibility: likely, not yet demonstrated.** The exact blocker if it fails will be in M46.

**Value alignment** (COLOR CHROME EFFECT, FX BLUE):
- Stock menu texts are **pre-rendered per-language bitmaps**. Text IDs up to `0xcc9` map, through the language table at `*(0x1c923a8)` = `0x60ed00`, to a width and a bitmap. A row value is a 120-px bitmap with the word already right-aligned in it.
- Our values live in the supplementary text table (`0x4c2230`, IDs from `0xcca`; the same 10 metadata bytes, read by the same field readers `0x1c78a54`/`0x1c78ae0`/`0x1c78bb4`/`0x1c78c3c`).
- For those IDs the renderer substitutes fixed defaults (`0x1c78f68` returns width 50; `0x1c79004` returns 100 × 100; `0x1c79094` returns 0) and draws the glyph string from the metadata x. So every value starts at the same column (screen x 564).
- The language bank holds only "OFF" among our words; even "COLOR" is a bitmap, not text.
- **Fix (M46):** set each value text's metadata x from its rendered width, so it ends at stock's value edge (screen x 694). This is the native positioning field for supplementary text, not padding.
- **Limit:** our glyph text is narrower than stock's bitmaps ("OFF" 53 px against 61 px). Matching that exactly would need bitmaps in the language bank, which lies beside the unverified candidate region, so it is not proposed.

**Nested values** (GRAIN, HALATION): the M44 group rows are choice popups whose node fields the mod swaps at runtime (`mod/x100t_fx_settings.c`, `x100t_fx_event`). A popup cannot show per-row values. **Fix (M46):** build FILM EFFECTS, and later RECIPES, as stock full-page submenu nodes (kind `0x1e`, the MOVIE SET-UP form). Their rows show values natively and take values from the same hooked setting reads (`0x8a35b8`).

## 4. M46 plan (dedicated)

1. A collision-free tab key, plus an availability row for setting 5 in shooting mode; then show the column with nine tabs (scrolling) and the transitions SHOOTING 5 ↔ 6 ↔ SETUP 1.
2. A SHOOTING 6 page of native kind-`0x1e` rows:
   - FILM EFFECTS (GRAIN, HALATION, COLOR CHROME, FX BLUE);
   - RECIPES;
   - space for future controls.

   The four M44 rows leave tab 5, which restores stock SHOOTING 5 exactly (WIRELESS COMMUNICATION back in place).
3. Right-aligned values through per-string metadata x; current values on the submenu pages; checks after recall, restart, reset and cancel.
4. If tab registration fails: report the blocker. The fallback would be a FUJIMOD section reachable only from a stock location Bryce has rejected, so the choice returns to him.

## 5. Interface criteria status (M45)

| Criterion | Status |
|---|---|
| Stock fonts, colors, highlights, icons | rows use stock records; values are glyph text, slightly narrower than stock bitmaps |
| No untabbed page | **not met**: the M44 rows still overflow (M46) |
| Right-aligned values | **not met** (diagnosed; M46) |
| Nested current values | **not met** (diagnosed; M46) |
| MENU/OK, BACK, cancel, current value in pickers | met (M44 screenshots) |
| No stock rows removed or duplicated | met |
