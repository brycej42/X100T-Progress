# X100T M64: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Measured on the final M64 build: `fx.bin` sha `47831fdd0bcff0a2561f24e5416fa8ca67332ec6379d7cafd8d97b9b5a5043f8`, sections from `llvm-readelf -S`, symbols from `llvm-nm -S`.

## 1. Camera memory

| Item | M63 | M64 | Change |
|---|---|---|---|
| Mod image (region 327,680 bytes) | 292,116 | 302,700 | +10,584 |
| Headroom | 35,564 | 24,980 | −10,584 |
| `.text` | 97,896 | 103,716 | +5,820 |
| `.bss` | 194,164 | 199,948 | +5,784 |
| `.data` | 32 | 32 | 0 |
| `.ARM.exidx` | 16 | 16 | 0 |
| Mod state (65,536) | 48,456 | 48,456 | 0 (the new 0x100 block sits in a free gap) |
| `.state_bss` | 36,168 at `0x5f3000` | 36,168 at `0x5f3000` | 0 |
| Spill | off | off | |
| New full-resolution buffer | none | none | |
| Regions | film adapter `0x4d0000`; menu data `0x510000`; image `0x5a0000`; state `0x5f0000`–`0x600000` | unchanged | no new guest region |

## 2. By category

| Category | Added in M64 | Where |
|---|---|---|
| MONOCHROMATIC COLOR | code (prepare, apply, recipe text parse and write), the 512-byte offset table `mono_table` (`.bss`), the 16-byte report `x100t_fx_mono` | image; 294,796 bytes after this alone (+2,680) |
| UPDATE RECIPE | code (the operation's 23 `update_` functions, `serialize_titled`), the 4,096-byte RAM copy of the original file `update_original` and the 64-byte name `update_name` (`.bss`) | image; +7,904 |
| UPDATE RECIPE report and row | `x100t_fx_update`, 0x100 bytes at STATE + 0x1400 | state: the gap 0x1400–0x2000 was free; `memory_layout.STATE_BLOCKS` checks it does not overlap, and the blocks still end at STATE + 0x2cc0 |
| Settings values | WARM-COOL and MAGENTA-GREEN use words 18 and 19 of the existing 32-word values block | state: no change |
| Recipe struct | 48 → 50 bytes; the C1–C7 block 7 × 50 = 350 of its 0x160 bytes | state: no change |
| Menu rows and icons | one page slot, two icons, one setting ID (0x400) | existing tables (`X100T_M64_NATIVE_MENU_EXPANSION.md`) |

**Largest single item:** `update_original` (4,096 bytes). It holds the original recipe file so a failed replace is restored from RAM even if UPDATE.BAK cannot be read back. It is the size of the recipe text buffer (`TEXT_BYTES`), so any file the library can hold fits.

## 3. Still pass

- MONOCHROMATIC COLOR works in place on the developed plane, inside the saved window; no scratch was added.
- The still-pass scratch peak is M63's (503,168 bytes): no other still-pass code changed.

## 4. Not measured

- Host process memory of the emulators.
- No memory region was scanned, claimed or verified for hardware.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
