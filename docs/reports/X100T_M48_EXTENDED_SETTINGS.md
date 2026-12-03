# X100T M48: FILM EFFECTS RESET, extended noise reduction and tone

*FILM EFFECTS pages and the reset are ours, built on stock's menu and confirmation. Grain and halation are Taylor Chapman's engines. X100T research and development by Bryce Joles.*

2026-11-30. Evidence level: full emulated boots of firmware 1.11 under the approved emulator; stock code read statically. No camera.

## FILM EFFECTS RESET: EMULATOR VERIFIED

**Where:** SHOOTING MENU 6 > FILM EFFECTS > RESET, the sixth and last row of the page, which holds six rows. Its one choice, FILM EFFECTS RESET, opens stock's own confirmation:

- FILM EFFECTS RESET
- RESET FILM EFFECTS OK?
- RESET SETTINGS TO DEFAULT
- OK / CANCEL, opening on CANCEL

**What OK does:** sets the eight live effect values to their defaults and saves the settings file. The defaults are each value's 0, which is also what an absent file key reads as:

| Effect | Default |
|---|---|
| Grain roughness | OFF |
| Grain size | SMALL |
| Halation strength | OFF |
| Halation color | WARM |
| Halation size | REALISTIC |
| Color Chrome | OFF |
| FX Blue | OFF |
| Clarity | 0 |

**What it leaves alone:**

- C1–C7 effect sets;
- recipes and card films;
- every stock setting;
- stock's SET-UP RESET (SHOOTING MENU RESET and SET-UP RESET).

### How it is built

**The row.** A 44-byte clone of stock's SET-UP RESET node (0xAB0918, setting 0x56), placed on the FILM EFFECTS page with the page's group (`src/x100t_dev/fx_menu.py`, `PAGE_ACTIONS`). Setting 0x56 makes it an action row with no value. Its single choice record carries our FILM EFFECTS RESET text.

**Opening the dialog.** The shooting menu is stock UI machine 0x4B. Its state halfword is at 0x15EEB9C + 2 × 0x4B, and its handler table is at 0x138C050. Stock's own confirmation is state 8, screen 0x435: the CUSTOM SETTING reset dialog that stock's generic OK handler opens at 0xFDD914–0xFDD94C. OK on our choice reaches the generic handler, where `x100t_ok_entry` (0xFDD3C8, the M46 hook) opens that same state and screen. The mod saves the machine's state from before the dialog.

**Wording.** While our row is the menu manager's current node, the grid-draw call at 0x19AAABC draws:

- title 0x535 as FILM EFFECTS RESET;
- question 0x536–0x53C as RESET FILM EFFECTS OK?;
- note 0x53D as RESET SETTINGS TO DEFAULT.

Stock's question is CUSTOM n RESET OK?, one text per slot (C1–C7), chosen by the current slot. OK 0x53E, CANCEL 0x53F and the guide 0x540 stay stock's.

**Leaving the dialog.** Stock's state-8 OK handler 0xFDDC18 (handler slot 0x138C164) and BACK handler 0xFDF5F4 (slot 0x138C1D4, found in run m48-reset-backtrace) are wrapped by verified word writes:

- OK on OK, on our row, resets the effects, then sets the cursor to CANCEL so stock's own handler leaves the dialog. Stock's OK action (event 0xAB, 0x52) is therefore never sent. Probe m48-reset-probe4 showed that action faults later in our context.
- CANCEL and BACK run stock's handler unchanged.
- Stock leaves to state 6, the choice list of a row on a SHOOTING tab. Our choice list is on a page, and in state 6 the page's BACK no longer returned to the SHOOTING list (run m48-reset-probe5 and the first m48-reset-cancel). So on our row the machine returns to the state saved at opening, 0 in every run.
- On any other row each wrapper calls stock's handler alone, and stock's busy checks are kept.

### Evidence (`reports/m48-prov/reset.json`, `reports/m48_tools/reset_check.py`)

Every image is compared on decoded pixels. The files also differ outside the image data (EXIF, thumbnail) between drives.

| Run | What it shows | Result |
|---|---|---|
| m48-reset-cancel | every effect set, RESET, CANCEL, then the page | values unchanged; chart pixel-identical to m48-all-effects; no reset |
| m48-reset-back | BACK inside the dialog | values unchanged; page and menu left normally; chart = m48-all-effects |
| m48-reset-ok | every effect set, saved to C3, RESET, OK | the page shows OFF / 0 at once; live values all 0; chart pixel-identical to m47-chart-off; one reset; card saved |
| m48-reset-restart | cold boot from m48-reset-ok's card | values still 0; chart = effects off |
| m48-reset-restart-c3 | after the restart, select C3 | C3's saved effects come back (2, 1, 4, 0, 2, 2, 2, 3); chart = m48-all-effects |
| m48-reset-stock | every effect set, stock SHOOTING MENU RESET, OK | FILM EFFECTS values kept; chart = m48-all-effects; no FILM EFFECTS dialog or reset |

The counters at STATE + 0xB60 record dialogs, resets, passes to stock and replaced texts. They are read with `--peek` (read only).

### Limits

- The wording replaces stock texts only while our row is current. The question's metrics are borrowed from the first stock text it replaces (0x536), and the drawn width was checked visually.
- The pre-dialog state is restored from a saved value. Only the paths exercised above are verified: OK, CANCEL, BACK, restart, C3 recall and stock RESET.
- Hardware not verified.

## Extended NOISE REDUCTION: BLOCKED

The emulator does not model noise-reduction pixel processing. Stock NR −2, 0 and +2 JPEGs are pixel-identical under emulation (X100T_TONE_AND_NR.md, run set `reports/nr`). Stock −2 already sets the identified strength words (FFF44010/FFF44014) to 0. Any extension or OFF mode would change stages whose X100T meaning is unproved, with no way to see the result. Nothing was implemented. Inventory: NOISE REDUCTION modes, BLOCKED. This was not reinvestigated in M48.

## Extended tone: NOT IMPLEMENTED

Stock HIGHLIGHT and SHADOW TONE are a hardware curve: highlight at FFF44120–FFF44130, shadow at FFF44108–FFF4411C.

- An override at H+0.5 between stock's words was shown on PROVIA only (X100T_TONE_AND_NR.md).
- The words depend on the film and on the other tone control.
- There is no stock or other established reference beyond ±2.

So no step outside ±2 and no half step is exposed. Inventory: unchanged, NOT IMPLEMENTED. This was not reinvestigated in M48.

## Interface

FILM EFFECTS is now full: GRAIN EFFECT, HALATION EFFECT, COLOR CHROME EFFECT, COLOR CHROME FX BLUE, CLARITY, RESET. A further control needs another native nested page, as GRAIN and HALATION have, not an overflow page.

## Compatibility

- No file key, range or default changed (`LIMITS {3, 2, 5, 3, 3, 3, 3, 11}`).
- Settings files, C1–C7 and recipes from M47 and earlier read as before: halation_size, ULTRA and clarity included.
