# X100T M81 — Color Chrome tables and capacity recovery (Track G)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Static analysis and host compilation only; nothing installed or run on the emulator for this track.

**Classification: HOST-ONLY.** Nothing was relocated. The candidate saving is measured, not applied.

## 1. The Chrome tables cannot move to capture-only scratch

* `static struct x70_chrome_tables tables` (`x100t_still_effects.c:63`) is 50,372 B of BSS: Taylor's `map[128×128]` u16 (32,768 B), `gates[256]` (1,024 B), `shares[128×128]` (16,384 B), config and ready flag (`adapted/taylor/color-chrome/include/x70_color_chrome.h`).
* They are built once (about 9 M instructions) and kept between shots while the effect and FX Blue settings are unchanged.
* The RAW CONVERSION pass (M66) runs Color Chrome **with no lease**. A table needed there cannot live only in the pass lease or in capture scratch; the brief forbids that relocation, and it would break Chrome in conversions.
* Leasing them in capture while keeping the BSS copy for conversions would free nothing. Taylor's engine stays unchanged, so the table layout is not repacked either.

Result: the 50,372 B stays. Relocated memory is not counted as eliminated memory anywhere in M81.

## 2. Measured candidate: Thumb-2 for the size-optimized files

`reports/m81_tools/thumb_measure.py` recompiles every C source exactly as the default build does, and again with `-mthumb` in place of `-marm`, and compares .text + .rodata + .data (`reports/m81-prov/memory/thumb.json`):

| File (-Oz) | Saving |
|---|---|
| `x100t_fx_recipes.c` | 10,920 B |
| `x100t_fx_settings.c` | 2,604 B |
| `x100t_fx_directory.c` | 898 B |
| `x100t_fx_profiles.c` | 556 B |
| **Size-optimized total** | **14,978 B** |
| All C objects (reference; includes the -O2 photographic code, not proposed) | 29,790 B |

The four menu and storage files would roughly double the remaining headroom (13,076 B default; 7,332 B with SMOOTH SKIN; mod image region 327,680 B at 0x5a0000). Not applied, because:

* hook sites are patched with ARM `BL` (`bl()` in `still_effects.py`); a Thumb target needs `BLX imm` at every such site and bit 0 set on every function pointer handed to stock (menu callbacks, tables);
* stock's indirect calls (`BLX reg`, `LDR pc`) interwork on ARMv7, but each entry must still be checked;
* a mixed-state image needs its own qualification (menus, storage, recipes through native walkthroughs).

Ranked for M82.

## 3. Linked-image capacity

* **Default image: 314,604 B, +1,400 B over M80's 313,204 B** (headroom 13,076 B of the 327,680 B region). The encoder index hook, the exact size table, `x100t_raf_records` and `x100t_shape_current` are linked but inactive: their hooks are installed only with `X100T_PLAYBACK=1` / `X100T_RAF_GEOMETRY=1`.
* SMOOTH SKIN development builds: 320,348 B (+5,744 B).
* Nothing was saved or relocated in M81.

The largest BSS consumers remain grain (104,460 B), Chrome (50,372 B) and the recipe store (35,100 B); `.state_bss` halo tables (36,168 B) are outside the image. In-pass memory: X100T_M81_PIPELINE_MEMORY.md.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
