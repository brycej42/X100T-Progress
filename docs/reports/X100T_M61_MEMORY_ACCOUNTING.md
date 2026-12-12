# X100T M61: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **No mod code changed in M61, so no figure changed.**

## Verification method

- Every file under `mod/` and `src/` (58 files) was checked against `records/m60-end/sources.sha256`. Result: all match.
- The build is the sealed M58 build7: `reports/custom-run/build7/nand.bin`, sha `b99e66ed…`, unchanged.
- The figures were therefore not rebuilt. They are the sealed M58 layout figures (`reports/m58-prov/budget.json`).

| Item | Value | Source |
|---|---|---|
| Mod image | 292,116 bytes of 327,680 | `budget.json` `m58.bytes`, `image_limit` |
| Headroom | 35,564 bytes | `budget.json` `m58.headroom` |
| Sections | `.text` 97,896; `.bss` 194,164; `.data` 32; `.ARM.exidx` 16 | `budget.json` |
| State region | 48,456 of 65,536 bytes; `.state_bss` 36,168 at `0x5f3000` | `budget.json` `state` |
| Still-pass scratch lease | 503,168 bytes peak | M48/M51 (`X100T_M51_MEMORY_BUDGET.md`); the pass code is unchanged |
| Spill | off (`X100T_FX_SPILL` unset) | unchanged |
| Keyboard | stock buffers `0xcbc568`–`0xcbc670` (stock-owned). No mod memory was added | `X100T_M61_NATIVE_KEYBOARD.md` |

**Cost of what M61 designed but did not build:**
- **Rename:** one text buffer. The existing 4,096-byte `save_text` and the read buffer would be reused, so little new static memory is expected. Not measured.
- **Custom names:** about 7 × 64 bytes at most in the favorites record.

No safe region was verified or scanned.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
