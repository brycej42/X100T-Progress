# X100T M75: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track G. Measured from the build's own ELF and image with `reports/m71_tools/memory.py` (unchanged). Output: `reports/m75-prov/memory/memory-plan-size5.txt`.

## Image

| Build | Image bytes | sha256 | `.text` | `.bss` in image | Headroom to 327,680 |
|---|---|---|---|---|---|
| plan-f (M73/M74) | 308,284 | `d47511d1…58bb` | 109,180 | 199,036 | 19,396 |
| **plan-size5 (M75)** | **311,652** | `76efc127…3ca191` | 112,388 | 199,204 | **16,028** |

**M75 cost:** +3,368 bytes. `.text` grows by 3,208 bytes, `.data` stays 32 bytes, and `.bss` grows by 168 bytes.

**Image hash:** equal to every M75 run's install read-back (`image_readback_sha256`).

**Unchanged:**
- spill stays disabled;
- `--card-budget 327680` is preserved;
- identical-function folding candidates stay 152 bytes;
- the zero run is 199,219 bytes.

## Where the bytes went (llvm-nm sizes)

| Symbol | Bytes | Role |
|---|---|---|
| x100t_shape_build_metadata | 556 | Exif dimension rewrite (eligible blocks only) |
| x100t_shape_footer | 288 | IMAGE SIZE footer dimensions |
| x100t_shape_bounds | 244 | aligned crop of a size |
| x100t_shape_setup_descriptors | 200 | encoder input and packet crop, refusals |
| x100t_shape_initialize_stream | 108 | stream crop and small-image letterbox |
| shapes (static) | 96 | per-size crop table |
| aspect_of, key, chosen, row_key, size_of, restore | 80, 64, 60, 52, 32, 24 | IMAGE SIZE key mapping |
| entries (size, aspect, footer, translate and row-state additions) | assembly | `x100t_still_entry.S` |
| `.bss`: crop_packet 80, crop_input 44, x100t_shape_report 32, x100t_shape_ratio 4 | 160 + alignment | per-image working copies and the report |

The probe ring (`X100T_SHAPE_PROBE`) is not compiled into plan-size5.

## Runtime memory in M75 features

| Feature | New memory | Note |
|---|---|---|
| Crop | none beyond the 124-byte packet and input copies | the encoder's own window; no image buffer |
| Exif rewrite | none | in place, in stock's common block |
| Small-image letterbox | none | fills stock's 320×240 buffer in place |
| Persistence | 4 bytes of the FXSETS record | `aspect` at offset 452; reserved 56 → 52; still one 512-byte sector |
| Menu | added rows in the plan's menu data area (`fx_menu.size_choices`) | nine child records copied from the size's 3:2 rows, value rows 12-21 |

No full-resolution image buffer and no guest memory region were added. ULTRAFINE's allocation of 11,985,408 bytes is unchanged.

## Targeted optimization

None was applied. The 16,028-byte headroom is enough for M75, and the candidates are unchanged from M73:
- identical-routine folding (152 bytes);
- `.bss` zeros in the image (the loader's format would change).

B-14 (burst memory ownership) is unchanged and was not resolved by ignoring ownership.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
