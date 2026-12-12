# X100T M70 — NOISE REDUCTION: stock characterization, register contract, named modes

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B. Experimental emulator. Data: `reports/m70-prov/measure/nr.json`, `isp-words.json`.

**Result: the documented FujiMod NR-mode register contract exists on the X100T's still engine at the same addresses,
and stock NR drives its luma strength word as documented. No named mode is implemented.** The emulator does not render
NR, so a mode's photographic effect cannot be validated, and the X100T writer of these words is not located.

## 1. Stock pixels: NR has no effect in the emulator

| Runs | Scene | Decoded-pixel SHA-256 (all values) | Max pixel difference |
|---|---|---|---|
| NR −2, −1, 0, +1, +2, ISO 200 | m70-noise | `868a1da5f17e…` | 0 |
| NR −2, 0, +2, ISO 200 | m70-detail | `d1b5fe463d5c…` | 0 |
| NR −2, 0, +2, ISO 3200 | m70-noise | `93bf69864574…` | 0 |

* The field reads back 0, 1, 2, 3, 4 at 0xca2b90.
* The JPEG files differ in one byte only, offset 0x425 (the MakerNote NR tag).
* Luma and chroma std, speckle counts, grating contrast and edge widths are identical across values. For example, luma σ 16 reads 20.536 at every NR value.
* Cause: the still model leaves spatial filtering and RAW denoising unmodeled (`emulator-exr2-isp-output/src/still.rs`, module comment and line 98).
* The ISO 3200 runs at 1/125 f/8 were overexposed (most cells clip at 255). They are kept; they show the same identity.

## 2. What stock programs: still-engine words per NR value

Read from `exr2-isp-still-processor` after the shot (r[0] = FFF30000). NR changes only these words; no other still-engine register changes:

| Word | NR −2 | NR 0 | NR +2 |
|---|---|---|---|
| FFF44010 | 00000000 | 00960096 | 00fd00fd |
| FFF44014 | 00180000 | 00180096 | 001800fd |
| FFF44300 | 00010101 | 00010101 | 00000101 (bit 16 cleared) |

* +2 / 0 = 253 / 150 = **1.69×**, the documented "+2 = 1.7×" at ISO ≤ 1600.
* −2 = off, the documented "−2 = off up to ISO 640" (this run: ISO 200).
* Color NR words are equal at every level, also as documented.

## 3. The named modes' contract on the X100T

FujiMod's noise-reduction design (the private upstream repository `noise-reduction/README.md` (private source) and `DESIGN.md`, read only, nothing copied) defines the four rows as still-engine words on top of stock −2. Their base values on the X100T (NR 0, ISO 200):

| Stage | Word | X100T base | LUMA NR OFF | COLOR NR LOW | SPECKLE NR ONLY | NR OFF |
|---|---|---|---|---|---|---|
| Luma texture stage | FFF4401C–28 | 0029001d 001d0029 00190032 0016003f | 0 | 0 | 0 | 0 |
| Demosaic texture threshold | FFF44228 | 00c800c8 | 0 | 0 | 0 | 0 |
| First wide color pass | FFF4462C bit 0, FFF44634 | 01000001, 20181818 | stock | fields 63 | off | off |
| Second wide color pass | FFF44638 bit 0 | 00000000 (ISO 200) | stock | off | off | off |
| Color median (mode 19) | FFF44500 bit 4 | 31110111 (set) | stock | stock | on | off |
| Small color blur (mode 20), mode 13 | FFF44500 bits 0, 28–30 | set | stock | stock | off | off |

Every word exists on the X100T with a non-trivial stock value and the documented field shape. So the contract maps
onto the X100T **at register level**. Its photographic meaning on the X100T is not verified: the FujiMod evidence is
X70 camera development, and the emulator cannot render it.

## 4. Why no mode is implemented

1. **No validation path for pixels.** The emulator has no NR stage, so walkthroughs could assert words but never the result. The constraints require an established contract; the word mapping alone does not show the X100T result.
2. **No hook point located.** The words are assembled at shot time.
   * Neither the texture sequence nor 0x20181818 / 0x31110111 appears in the firmware image as stored words. Only the single word 0x0029001d appears, at 0xb1e270.
   * They are not resident in idle DRAM.
   * The X100T equivalent of the X70 copy sites (`image_registers_read`, ten group writers) is not found.
3. **No source.** a private upstream change (the aspect-ratio and NR reference) is not available locally and its permission is unknown (M66). No code was taken from the private upstream repository: only its documentation was read.

**Next steps:**
* Locate the still-engine upload. A write watch on FFF4401C during a shot needs an MMIO write trace in the experimental runner.
* Then add an emulator NR stage, or obtain camera evidence, before any mode.

## 5. SMOOTH SKIN interaction

None. SMOOTH SKIN is not implemented (X100T_M70_SMOOTH_SKIN.md).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
