# X100T M71 — memory optimization

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. **Status: measured; nothing changed.** The image is unchanged: 306,168 bytes of
327,680, headroom 21,512, sha256 e9a1f9b4…2dcc9.
Tool: `reports/m71_tools/memory.py` on `reports/grain-arm/build/m68-final` (the build that produced the current image),
output `reports/m71-prov/measure/memory.json` (cce92335…).

## Sections (layout.json and the linker's ELF)

| Section | Bytes |
|---|---|
| .ARM.exidx | 16 |
| .text (code and read-only data) | 107,164 |
| .data | 32 |
| .bss (written into fx.bin as zeros) | 198,936 |

The largest symbols are buffers: tables 50,372, canvas 30,720, x70_grain_patterns 32,768, filtered 16,384, lanes
12,288 and pristine_records 10,240. `x100t_halo_tables` (36,168) is already outside the image, in `.state_bss`.

## Candidates (measured, not applied)

| Candidate | Measured | Region saving |
|---|---|---|
| Fold duplicate runtime routines (__aeabi_memclr, __aeabi_memclr4, __aeabi_memclr8 (28 B); __aeabi_memcpy, __aeabi_memcpy4, __aeabi_memcpy8, memcpy (32 B)) | 152 bytes | 152 bytes |
| Keep .bss out of fx.bin (objcopy flag) | 198,936 bytes of zeros | **0**: .bss occupies the region at run time either way; only the stored file would shrink, and the installer would then have to zero it |
| Move buffers to unverified memory or enable spill | — | not allowed by the brief |

M71 has no change that is both measured and permitted and is worth its regression risk. The 152-byte fold touches
runtime-library symbols that every effect uses, and was not applied.

## Validation

No section moved and no layout was changed, so the brief's section, behavior and output checks are unchanged. The final
regression covers them (TEST_RESULTS.md, M71).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
