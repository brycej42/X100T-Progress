# X100T M71 — cross-body function matching

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Tool: `reports/m71_tools/match.py` -> `reports/m71-prov/measure/match.json` (sha256 f73f98df…).
Inputs: the verified X100T 1.11 stock image (`x100t_dev.stock_image`) and the private upstream repository `firmware/mapped/x70-110.elf`
(read only; loadable segments).

## Method

* **Signature:** the first 12 ARM words of a routine with immediates, branch offsets and literal words masked. Kept:
  the condition, the opcode class and the register fields; block-transfer register lists are kept whole.
* **Match:** an exact masked-sequence hit at any 4-byte-aligned address.
* **Existing tools first:** the private upstream repository's `tools/arm_corpus.py` was tried for naming. Its decomp index does not load on
  Windows (`No module named 'fcntl'`), so names were read from `decomp/app/symbols/*.txt` with `rg`.

## Results

| X100T target | Own image | X70 hit (decomp name) | Random 64 MiB | X70 resources | Permuted registers |
|---|---|---|---|---|---|
| 0x97dff4 descriptor copy | 0x97dff4, 0x97e068 | 0x97a748 image_registers_read, 0x97a7bc image_registers_write | 0 | 0 | 0 |
| 0x97e068 twin | same pair | same pair | 0 | 0 | 0 |
| 0x93b4cc grid lookup | 0x93b4cc only | none | 0 | 0 | 0 |
| 0x109bf18 gain blend | 0x109bf18 only | none | 0 | 0 | 0 |
| 0x93d93c gain encoder | 0x93d93c only | 0x93aad0 processing_configure_curves | 0 | 0 | 0 |
| 0x93dc34 group writer | 7 sites (0x93cb44, 0x93cd30, 0x93d7b4, 0x93d8d8, 0x93dc34, 0x93df08, 0x93f3e8) | none | 0 | 0 | 0 |

## Controls

* **Positive:**
  * each target is found at its own address;
  * 3 of 6 are unique in their own image;
  * the copy pair and the group template are not unique, and are reported as families, not single matches;
  * the two X70 hits carry the decomp names expected for these functions.
* **Negative:**
  * 0 hits in 2^24 seeded random words;
  * 0 hits in X70 `resources2.bin` (data);
  * 0 hits with register fields permuted.

## Limits

* The first 12 words cannot tell the two copy directions apart. Direction comes from the X100T bus observation
  (0x97dff4 writes MMIO, `X100T_M71_REGISTER_WRITERS.md`), not from the signature.
* No X100T hook was derived from any match.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
