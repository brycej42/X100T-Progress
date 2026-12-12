# X100T M74 — memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track G. Measured from the build's own ELF and image with `reports/m71_tools/memory.py` (unchanged). Output: `reports/m74-prov/memory/memory-plan-f.txt`. **Status: no mod code changed in M74, so the image is M73's plan-f byte for byte. Nothing was reclaimed, and no saving is reported.**

## Image

| Build | Image bytes | sha256 | `.text` | `.bss` in image | Headroom to 327,680 |
|---|---|---|---|---|---|
| plan-f (M73 final, build 11640; the M74 build) | 308,284 | `d47511d1…58bb` (re-hashed 2026-12-10) | 109,180 | 199,036 | **19,396** |

* The re-measurement equals M73's (`reports/m73-prov/memory/memory-plan-f.txt`): sections, the largest objects, folds (152 bytes by body) and the zero run (199,059 bytes at offset 109,225).
* `memory_layout.py`, the installer and the loader checks are unchanged.
* Experimental spill stays disabled.
* `--card-budget 327680` is preserved.

## Runtime memory in M74 features

| Feature | New memory | Note |
|---|---|---|
| Fractional tone after a power cycle | none | the existing FXSETS record and stock's NAND |
| C1–C7 half steps | none | the existing `fx_set` slots (22 values each, including FX_TONE_HL / SH) |
| FILM SIMULATION BKT with added films | none | the existing bracket conversion tables in the plan's data area (`film_menu.py`) |
| Effects in brackets | none | per-frame lease acquired and released inside `x100t_fx_begin` |
| Effects in CONTINUOUS | none | not applied (X100T_M74_BURST_EFFECTS.md) |

No full-resolution buffer and no guest memory region were added.

## Setting and page capacity

* **Settings and identifiers.** No new setting, persistent identifier, state block, film or menu row.
* **Bracket picker.** 20 films in each of the three FILM pickers, unchanged from M73.
* **FILM EFFECTS page.** Unchanged: GRAIN EFFECT, HALATION EFFECT, COLOR CHROME EFFECT, COLOR CHROME FX BLUE, CLARITY, LIGHT LEAKS, then further rows ending in RESET (`m74-x-effects`).

## Candidates (unchanged from M73)

| Candidate | Measured | Decision |
|---|---|---|
| Identical runtime routines | 152 bytes by body | not adopted: no regression or installer pass on a folded build |
| `.bss` zeros in the image | 199,036 bytes | not changed: the loader's image format would change |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
