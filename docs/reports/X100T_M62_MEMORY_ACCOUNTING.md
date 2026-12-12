# X100T M62: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **No mod code changed in M62, so no figure changed.**

## Verification method

- All 58 files under `mod/` and `src/` match `records/m61-end/sources.sha256` (`sha256sum -c` over the lines, saved as `reports/m62-prov/mod-src-from-m61-end.sha256`).
- The build is the sealed M58 build7 (`reports/custom-run/build7/nand.bin`), unchanged.

## Figures

| Item | Value |
|---|---|
| Mod image | 292,116 bytes of 327,680 |
| Headroom | 35,564 bytes |
| Sections | `.text` 97,896; `.bss` 194,164; `.data` 32; `.ARM.exidx` 16 |
| State region | 48,456 of 65,536 bytes |
| Still-pass scratch lease | 503,168 bytes peak |
| Spill | off |
| Second full-resolution buffer | none |

All values are from `reports/m58-prov/budget.json`, as M61.

## M62 work outside the image

| Work | Memory |
|---|---|
| P12 | changes the experimental emulator's catalog, not camera memory |
| RAW CONVERSION | ran stock code in stock memory |
| Keyboard and monochrome registers | static analysis only |

No memory region was scanned, claimed or verified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
