# X100T milestone 33: hide-films picker fix, upstream alignment, handoff and M34 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties and andywot. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused; hide-films rules follow FujiMod's published behavior.*

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## 1. Baseline

| Check | Result |
|---|---|
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e…60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; status identical to `m32-end` (20 modified, 0 untracked) |
| `records/m32-end` | 457/457 |
| Processes | none of ours |
| Frozen regression | **1,867 passed, 0 failed, 0 skipped, exit 0, 340.04 s** (17:18:36 → 17:24:20 −06:00); 1,753 input files hashed before and after, 0 differences (`reports/m33-prov/baseline/`) |

There were no discrepancies.

**Corrections to the brief:**

- The picker code is the emulator mod's C (`mod/`), not `src/x100t_dev`.
- It runs in emulated RAM, inside the candidate. "Host-side" is accurate only in the sense of "emulator only, never firmware".
- The pickers keep **stock's** order, not ID order.
- The host recipe editor cannot name a card film, so card-film recipes are written as card text.
- `justjake/fujihack` does not exist.

## 2. The picker fix

**Defect, reproduced** (`m33-prefix-hide3-c1`, `m33-prefix-hide3-c3`; card `hide3` hides 0, 5 and 202):

- After a recall into hidden Sepia (5) or hidden card film 202 (value 26), all four pickers lack the current film.
- The stock picker opened on **Velvia** while the camera was set to Sepia (`drive-13-panel.png`).

**Cause.** `publish_cards()` builds rows once, when the card loads. It keeps the film current at that moment but never follows a later recall.

**Fix** (3 files; pre-change copies in `reports/m33-prov/*.m32`):

- `mod/x100t_fx_recipes.c`: new `fx_film_rows_follow()`. If the load has finished, it resets `cards_published` and reruns `publish_cards()`. Rows are rebuilt from the pristine copy, which is captured once per boot, so stock's order is kept and no row repeats.
- `mod/x100t_fx_settings.h`: declaration.
- `mod/x100t_fx_profiles.c`: `recall()` calls it after `fx_film_fallback()`, outside slot editing (the same condition as the fallback). This covers recipe recalls and plain C1–C7 copies.

The fix adds no new state and runs only in the emulator. The mod's picker tables live in its film-menu area, [0x510000, 0x52F000), inside the candidate by design.

**Verification** (all four pickers identical in every run):

| Run | Film set | Result |
|---|---|---|
| `m33-fix-hide3-c1` | Sepia (hidden, last in stock order) | row present at stock's position; picker opens on **SEPIA** |
| `m33-fix-hide3-c3` | card 202 (hidden) | row present; picker opens on card film 3, "Base pro-neg-std" |
| `m33-fix-hide3-c2` | Provia (hidden, first) | row present, first |
| `m33-fix-hide3-c1-then-c4` | Sepia, then Velvia (visible) | Sepia's row leaves again; 0, 5 and 202 all hidden |
| `m33-fix-allhidden-c1` | Sepia, with every ID hidden | only the current film is shown (the mod's existing never-empty rule) |
| `m33-fix-unhidden-c1` | nothing hidden | the same set and order as M32's unhidden run |
| `m33-fix-restart-c1` | after power-off (`--halt --save-media`) and a reboot with no recall | still Sepia; picker opens on SEPIA |

**Image output.** Pre-fix and post-fix JPEGs and image planes are **byte-identical** for the same film. Hidden, unhidden and all-hidden runs give identical output.

**Status.** Hide-films stays **EMULATOR_ONLY**, not VERIFIED_OFFLINE.

## 3. End-to-end

- **Cards.** The host tools built the cards (`reports/m33_tools/make_cards.py`): recipes through `recipe_editor.CardLayout`, and the hidden list through `HideFilmsPage`. The page still refuses to hide every film. The all-hidden card was written directly to test the mod's own rule.
- **Recipe EXIF** on three new shots: the MakerNote is unchanged, pixels are identical, and tagging twice gives identical bytes.
- **Persistence.** `films.hidden` lives on the card and the film setting in NAND; both survived power-off.

## 4. Upstream

See `X100T_M33_UPSTREAM_AUDIT.md`. The main facts:

- itsties' X100T port is now three or four PRs. a private upstream change (draft) builds 17 shared mods, and none of the named ones is film-sims, hide-films or recipes.
- **FujiMod #379 adds an MT5931 `capability_reply`** that lets the X100T's Wi-Fi button work in upstream's emulator.
- Our FujiMod pin is 1,288 commits behind main.

Nothing was fetched or merged.

## 5. Compatibility prototype

`src/x100t_dev/card_exchange.py` defines schema `x100t-card-exchange-1`. One JSON document holds:

- `films.hidden`;
- the slot assignments;
- the recipe and card-film objects;
- any other settings.

It round-trips with the `--recipe-card` layout for all three cards and refuses bad IDs, slots, names and missing recipes (8 cases). It is our own format; no upstream format exists to target.

## 6. Memory and safety

`reports/m33_tools/memory_recheck.py` runs stock only, with the whole candidate watched and the first and last pages reported separately:

- boot, language change and restore: **0 candidate bytes**, 0 on both edge pages;
- each change reloads only the bank (0x600000 and 0x620000);
- the boot edge blocks match M32.

The fix is mod code, which a stock session cannot run, so this confirms the stock picture is unchanged. Nothing was promoted: 12 UNKNOWN flash sites, 15 UNKNOWN register writes, 44 UNKNOWN values plus 1 UNSAFE_ESCAPE, and 1,028 held sites.

## 7. Regression

**1,910 passed, 0 failed, 0 skipped** (948 replay, 778 host, 128 static, 56 boot; 295.24 s, run alone, 1,823 files frozen) (see TEST_RESULTS.md). New tests:

- `test_m33_features.py` (host): the fix in source, the cards, the page refusal, exchange round trips and refusals, the tracker;
- `test_m33_scenarios.py` (replay): the defect before and after the fix, order, other hidden films, the switch back, no-hidden unchanged, all hidden, identical JPEGs ×5, persistence, EXIF ×3, the memory recheck.

The M32 known-defect test still passes on its recorded runs; its docstring now marks them as pre-fix evidence.

## 8. M34 plan

1. **WLAN.** Decide on a FujiMod pin move to #379 (`capability_reply`). If approved: fetch, rebuild, full regression, then a stock Wi-Fi-button session with the whole-candidate watch. A checked body input for WLAN is still needed in our harness.
2. **The `0x8A0000` descriptor directory** behind F16 and F19: F16 ends exactly at 0x4D0000.
3. **F03 and the other 11 UNKNOWN flash sites:** indirect targets in `0x951ffc` and `0x42190`, and pointer tables.
4. **Movie recording refusal** (warp packed422): static characterization. #377 covers playback only.
5. **Picker follow-up.** Rows rebuild after recalls. A film picked directly in a picker, while a hidden film is current, leaves the hidden row until the next recall or load. That is harmless (it is the film just left), but it is untested.
6. **Recipe editor.** Allow card-film recipes (`NNN.JSN`) so cards never need hand-written text.
7. **Device evidence** for the 15 register writes and the DMA maps (OFFLINE-REQUIRED); an independent per-value method for the 44.

## Constraints (unchanged)

- No camera, USB, FF80 command, service mode, ROM or flash capture, SD boot media, DAT image or RAM payload.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.
