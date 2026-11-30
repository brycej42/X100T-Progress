# X100T milestone 38: the custom-setting list icon (Gates 1–3)

*X100T research and development by Bryce Joles. Emulator only; the mod (C in emulated RAM, inside the candidate) is loaded. No camera.*

2026-11-21. **Fixed in the mod. Slot storage, picker rows, their order and hiding are unchanged.**

## Gate 1: reproduction and trace

**Reproduction.** With Velvia hidden and nothing else changed (no recipes), EDIT/SAVE CUSTOM SETTING shows CUSTOM 1 with the **STD (PROVIA)** icon. With Velvia visible it shows **V**. The other six icons are identical in both runs (`reports/m38-prov/trace1/`, `drive-10-panel.png`). The saved slot value is 3 (Velvia) in both.

**How it was traced** (all observation is read only; nothing feeds back into emulation):

1. `WATCH_ROWS`/`WATCH_END`, two new drive tokens in `src/x100t_dev/still_effects.py`. They watch CPU reads of the mod's picker tables (children and records, located through the card plan at STATE+0x1000) while the list draws.
   - Readers: `0xf5a7dc` (first key), `0xf5a808` (key scan), `0xf5a838` (record copy).
   - Hidden run: the copy reads **row 0's** record for C1. Visible run: it reads Velvia's row 1.
2. The routine is stock's generic menu-record lookup **`0xf5a6a4(menu, setting, value, word)`**:
   - `node = [0xb5929c + 4·menu]`, then the node or its child with that setting;
   - a scan of the children `(key, child)` pairs to `0x7ffffffe` for `key == value`;
   - the found index starts at 0 (`0xf5a7a8 mov ip,#0; 0xf5a7ac mov sl,ip`; `0xf5a758`/`0xf5a760` on the direct path) and **stays 0 when nothing matches**;
   - returns record word `word` of that row (`0xf5a830`: 32-byte records).
3. Instruction observation of its entry with setting 0x193 identified the callers: **seven call sites, one per slot**, `0x19fc9dc + 0x60·k`. Each:
   - reads the slot's film with `0x8a1600(0x193, …)`;
   - calls `0xf5a6a4(0x25, 0x193, film, 1)`; record word 1 is the icon;
   - stock then draws it at **`0x19fcc44`** (`bl 0x19aaab0`, r1 = screen row, r2 = icon) and **skips the draw when the icon is 0** (`0x19fcc34 cmp r2,#0`).
4. **SELECT CUSTOM SETTING uses the same seven sites** (`m38-trace-select-hidden-velvia`).

**Classification** against the brief's list:

| Source | Used? |
|---|---|
| The saved slot film ID | **yes**: the value looked up is the saved slot byte |
| The active film ID | no |
| The current picker row index | no |
| **A lookup into filtered visible rows** | **yes**: the mod's published (pruned) rows |
| A cached icon | no |
| A stock icon translation table | the icon is word 1 of the row's record; stock's fallback is row 0 |

**Cause.** The mod removes hidden films from the picker tables (M33–M36). The slot lists ask stock's lookup for the saved film's record in those tables. When the film is hidden and not live, it has no row, and stock returns row 0's record: the first visible film's icon.

**The defect is broader than C1/PROVIA** (`m38-pre-*`):

| Scenario | Slot | Pre-fix icon |
|---|---|---|
| Velvia hidden | C1 (3) | PROVIA's |
| PROVIA hidden, C1 = PROVIA | C1 (0) | **Velvia's** (row 0 is now Velvia) |
| everything hidden | C1–C7 | **all ASTIA's** (the only row) in EDIT/SAVE |
| card film 202 hidden, C7 = 202 | C7 (26) | PROVIA's |
| 202.JSN missing, C7 = 202 | C7 (26) | PROVIA's |

In SELECT CUSTOM SETTING, the slot under the cursor is previewed, so its film becomes live and shows correctly. The other slots show the defect.

## Gate 2: the fix (`mod/x100t_fx_recipes.c`, `x100t_fx_slot_icon`)

The seven call sites now call **`x100t_fx_slot_icon(menu, setting, value, word)`**. `install()` in `still_effects.py` verifies each still holds stock's `bl 0xf5a6a4` before redirecting it.

- It resolves the node exactly as stock does (`setting_children`). If the node's children are one of the mod's published picker tables, the record comes from the **saved film's own row**, hidden or not:
  - a built-in film: its **pristine stock row** (captured once per boot, before any hiding);
  - a card film: its card row (`table->rows`), **only if that card film is loaded** (`x100t_film_card_valid`).
- **A film with no row** (an unknown value, or a card film whose file is not loaded) returns **0**, which stock draws as no icon. Never PROVIA, never another film's icon.
- Anything else (another setting, word ≥ 8, a table the mod does not publish, before the first capture) goes to stock's lookup unchanged.

It does **not** publish rows, unhide anything, reorder, or touch C1–C7 storage or picker selection. It only changes which record the two slot lists read.

**Card films:** the supported card icon is the one the mod already gives a card film's picker row. A card film without a loaded file has no supported icon, so none is drawn.

**Pre-change copy:** `reports/m38-prov/x100t_fx_recipes.c.m37`. The diff is the one added block (`test_m37_mod_unchanged_except_the_fix`).

## Gate 3: tests (written first; red before the fix)

- `tests/test_m38_scenarios.py` (replay) reads, per slot, the value given to the lookup, the icon returned, and stock's draw call.
  - Run against the pre-fix runs (`X100T_M38_PREFIX=m38-pre-`), **11 fail and 6 pass** (`reports/m38-prov/red/pytest.log`).
  - The failures are the seven defect scenarios, plus the invalid-ID, change, before/after and hooks tests.
- Canonical icons come from runs where the film is visible: Velvia `0x3b0`, PROVIA `0x3ad`, card 202 `0xff000c0a`, and the other slot films.
- `tests/test_m38_gates.py` (host) checks the stock instructions behind the fallback and the draw, the trace runs, the fix's source, its installation, and the records.

**After the fix** (`m38-*`, ten scenarios; all 34 M38 tests pass):

| Scenario | Slot | Icon now | Drawn |
|---|---|---|---|
| Velvia hidden: list, OK, Cancel, SELECT, after restart | C1 (3) | Velvia's `0x3b0` | yes |
| deliberate change to PROVIA, after the save dialog's OK | C1 (0) | PROVIA's `0x3ad`; the other six unchanged | yes |
| PROVIA hidden | C1 (0) | PROVIA's `0x3ad` | yes |
| everything hidden | C1–C7 | each film's own | yes |
| card film 202 hidden | C7 (26) | 202's card icon `0xff000c0a` | yes |
| 202.JSN missing (no row) | C7 (26) | `0` | **no icon** |
| visible Velvia, visible 202 | all | identical to before the fix | yes |

- The icon changes only when the stored value changes: OK and Cancel on the stored film leave it, and the save dialog's OK changes it.
- Slot bytes, the live film after recall and restart, picker rows (stock order, no duplicates, hidden films still hidden), the four pickers' equality and the hooks are all verified.
- After the fix stock's lookup is no longer called from the seven sites.
- **Rendered:** `reports/custom-run/m38-hidden-velvia-ok/drive-10-panel.png` shows the V icon; `m38-invalid-202-c7/drive-10-panel.png` shows no icon for CUSTOM 7; `m38-all-hidden/drive-10-panel.png` shows every film's own icon.

**Recipe, card film, JPEG and EXIF on the fixed mod** (`m38-exchange-c3`, `m38-exchange-restart`):
- the card-film recall is complete (live film 26) and survives the restart;
- the JPEG is **byte-identical** to M37's (`1d507db2…`);
- EXIF tagging is metadata-only and idempotent; 54 characters fit and 55 are refused.

**Dial and pickers:** no input or encoder code changed. The dial facts (two firmware events per emulator detent) and the four picker routes are covered by the regression's replay tiers.

**Regression:** 2,073 passed, 0 failed, 0 skipped (`X100T_M38_HANDOFF.md`).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
