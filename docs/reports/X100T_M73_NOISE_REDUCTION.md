# X100T M73 — noise reduction: stock levels, ISO and the named-mode words

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track C. Experimental build 4, stage A (stock X100T 1.11, no mod), scene `m70-tone`, 1/500 s f/8. **Status: stock NOISE REDUCTION classified at Levels 1–3 for all five levels and three ISOs; FujiMod's named modes mapped to X100T words (Level 3 inputs only); no mode implemented or exposed. Level 4 is blocked by a stated emulator gap.**

## FujiMod's definition (authorized, read only)

the private upstream repository `noise-reduction/README.md` (private source) (local checkout, read only, nothing copied) defines four rows below −2 on the X70 as edits of still-engine words on top of stock −2: **LUMA NR OFF**, **COLOR NR LOW**, **SPECKLE NR ONLY**, **NR OFF**. They are camera-verified on the X70 (its README, session `ff80-film-calibration-20261102T090616Z-a1f4eb`). Its stage table names the luma texture stage FFF4401c–28, the demosaic texture threshold FFF44228, the wide color passes FFF4462c bit 0 / FFF44634 / FFF44638 bit 0 (ISO 3200+), and FFF44500 bits 0, 4 and 28–30. It leaves the rounding dither enables (FFF44300 bit 16, FFF4462c bit 24) unchanged. No generic luminance / chroma slider system is involved, and none was built here.

## New evidence: stock NR −2…+2 at ISO 200, 800 and 3200

Ten new bus-watched shots (`reports/m73_tools/runs.py` group `nr`, runs `m73-n-*`) plus M71's ISO 200 NR 0 shot (`m71-w-shot-base`). Every watch: 1,897 transactions, 0 omitted. Table and diffs: `reports/m73-prov/nr/nr-words.txt`. All words are written by pc 0x97e034.

| ISO | NR | FFF44010 | FFF44014 | FFF44300 bit 16 |
|---|---|---|---|---|
| 200 | −2 | 0x0000 0x0000 | 0x0018 0x0000 | 1 |
| 200 | −1 | 0x004f ×2 | 0x0018 0x004f | 1 |
| 200 | 0 | 0x0096 ×2 | 0x0018 0x0096 | 1 |
| 200 | +1 | 0x00d0 ×2 | 0x0018 0x00d0 | **0** |
| 200 | +2 | 0x00fd ×2 | 0x0018 0x00fd | **0** |
| 800 | −2 / 0 / +2 | 0x0009 / 0x0096 / 0x00fd | 0x0018 + the same | 1 / 1 / 0 |
| 3200 | −2 / 0 / +2 | 0x003f / 0x008c / 0x00c7 | 0x0018 + the same | 0 / 0 / 0 |

Findings:

1. **Field layout.** FFF44010 holds one strength s in both 16-bit halves. FFF44014 holds s in its low half and a constant 0x0018 in its high half. Observed s spans 0–253, all non-negative.
2. **Changing NR changes exactly FFF44010 and FFF44014** at every ISO tested, plus FFF44300 bit 16 where it flips (ISO 200 and 800 between 0 and +1). Nothing else in the still engine or the live-view bank changes with NR.
3. **Strength depends on ISO.** At ISO 200 and 800 the 0 and +2 values are equal (150, 253), but −2 differs (0 vs 9). At ISO 3200 all three are different (63, 140, 199): the range is compressed toward the middle.
4. **FFF44300 bit 16** is the bit the X70 definition calls a rounding dither enable. On the X100T stock NR clears it at +1 and +2 (ISO 200, 800) and at every level at ISO 3200. So stock NR does change it, by level and ISO.
5. **ISO alone changes 17 (ISO 800) and 39 (ISO 3200) addresses**, including the luma texture words FFF4401c–28 (ISO 200 0x0029001d… → ISO 3200 0x003900ec…), FFF44504–520 and, at ISO 3200, FFF4462c bit 24 cleared and FFF44638 bit 0 set.

## The named-mode words on the X100T (Level 3 inputs)

Every word the X70 definition edits is programmed on the X100T by the same writer (pc 0x97e034):

| Word | ISO 200 | ISO 800 | ISO 3200 | X70 meaning |
|---|---|---|---|---|
| FFF4401c–28 | 0029001d 001d0029 00190032 0016003f | 00350076 … 001a00b1 | 003900ec … 001f012d | luma texture stage |
| FFF44228 | 00c800c8 | 00c800c8 | 00c800c8 | demosaic texture threshold |
| FFF44500 | 31110111 | 31110111 | 31110111 | color median (bit 4), small blur (bit 0), mode 13 (bits 28–30) |
| FFF4462c | 01000001 | 01000001 | **00000001** | first wide color pass (bit 0); dither (bit 24) |
| FFF44634 | 20181818 | 20181818 | 20202020 | first pass fields |
| FFF44638 | 00000000 | 00000000 | **00000001** | second wide color pass, ISO 3200+ |

The X100T turns the second wide color pass on at ISO 3200, which is the X70 README's "ISO 3200+" condition. This is cross-body evidence that the X70 stage map applies to the X100T's still engine. It is evidence, not verification of each field's meaning on this body.

## Acceptance levels

| Level | Stock NR −2…+2 | Named modes (LUMA NR OFF, COLOR NR LOW, SPECKLE NR ONLY, NR OFF) |
|---|---|---|
| 1 Native setting selection | **established** (SHOOTING MENU 2 NOISE REDUCTION, every level) | not implemented: no rows exist on the X100T |
| 2 Firmware configuration | **established**: the five strength values per ISO above | the X70 word edits are known; the X100T base values are recorded above |
| 3 Processor register state | **established**: FFF44010 / 14 / 300 at the shot, 0 omitted | not produced: no mod writes them |
| 4 Experimental processing response | **blocked** | blocked |
| 5 Measured photographic behavior | not claimed | not claimed |
| 6 Physical verification | unauthorized | unauthorized |

## Why Level 4 is blocked

* **Exact failing condition.** The experimental still model (`emulator-exr2-isp-output/src/still.rs`) states "Spatial filtering remains unmodeled". Still words 0x04–0x34 — the spatial filter stages' configuration, which includes FFF44010 / 14 and FFF4401c–28 — are range-checked, retained and **not applied**. So no NR word, stock or named, can change an emulator pixel.
* **Last verified stage.** Level 3: the register state at the shot.
* **Missing dependency.** A still-engine spatial filter model in the experimental emulator whose output follows these words, or camera captures. An arbitrary smoothing filter would not establish Fujifilm behavior, and no guest-side compensation was added.
* **Next meaningful experiment.** Model the luma texture and color passes in an experimental-only build from the X70 stage semantics, then check that NR −2 → +2 orders smoothing correctly on a noise-and-detail scene. The model's identity would have to be recorded separately from build 4.

No named mode is in the default build, and none is exposed. NR OFF was not inferred by zeroing words.

## SMOOTH SKIN and GRAIN TEXTURE

No new definition or authorized implementation was found in the sources already indexed. No broad search was repeated, and no blur was built.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
