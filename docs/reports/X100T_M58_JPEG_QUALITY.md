# X100T M58: JPEG quality (ULTRAFINE, ULTRAFINE+RAW)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-04. **Status: EMULATOR VERIFIED** (inventory entry "ULTRAFINE+RAW / JPEG quality"). Hardware not verified. ULTRAFINE is **not lossless**: it is baseline JPEG with every quantizer 1, after 4:2:2 chroma subsampling and 8-bit YCbCr rounding.

## Definition

FujiMod (manual `image-size-and-image-quality`) adds two IMAGE QUALITY choices, **ULTRAFINE** and **ULTRAFINE+RAW**, keeps FINE and NORMAL, and warns that an ULTRAFINE JPEG can approach the size of the RAW. M58's rule was: establish the encoder destination capacity before implementing, keep the stock choices, and never allow an unbounded output.

## The stock encoder, established first (read only, runs `m58-j-*`, `m58-q-trace`)

| Item | X100T 1.11 |
|---|---|
| Table preparation | `prepare_tables` 0x1cb54c0 (r0 channel = request + 0xa0, r1 scale, r2 option, r3 kind) runs the scaler 0x10c205c twice: luminance → 0x18ccf90, chrominance → 0x18cc900 (64 bytes each); it records channel + 0x28/+0x2c and returns early unless channel + 0x24 == 1 |
| Submit | 0x1cb553c calls the preparation at **0x1cb5590**; submit is called from 0x1cb58a8 (the first submit) and from the retry 0x1cb567c |
| Primary scales | FINE 31, NORMAL 80. On overflow stock retries with larger scales (FINE noise: 31, 45, 66, 97, 143, 211; NORMAL noise up to 670) |
| Destination capacity | FINE's primary destination holds **11,985,408 bytes**; the retry ladder keeps the output inside it |
| Encodes per shot | The RAF preview (width 1920), the thumbnail and the secondary have their own requests and stock tables |
| Sampling | 4:2:2 (Y 2×1, Cb and Cr 1×1) |

**Quantization tables as saved** (first 16 entries, zigzag file order):

| | Luminance | Chrominance | Sums (Y, C) |
|---|---|---|---|
| NORMAL | 1 ×15, 3 … | 1 1 1 1 1 1 3 2 2 3 7 5 4 4 7 7 … | 262, 386 |
| FINE | 1 ×16 … | 1 ×10, 2 1 1 1 2 2 … | 100, 115 |
| **ULTRAFINE** | **1 ×64** | **1 ×64** | **64, 64** |

FINE is already close to all ones: its luminance table sums to 100 and its chrominance table to 115, against 64 for all ones. ULTRAFINE removes the rest.

## What was built

### The encoder hook (`mod/x100t_still_effects.c`, `mod/x100t_still_entry.S`)

- **Site:** the BL at 0x1cb5590 now goes to `x100t_prepare_entry`, installed by a verified word write. Stock prepares the tables first, with its arguments unchanged. Then `x100t_fx_quality_prepared(channel, scale, kind)` runs.
- **When it writes:** it writes 64 ones over both tables only if all of these hold:
  - this is the request the still pass armed: the main encode, not the RAF preview, thumbnail or secondary;
  - the scale is **FINE's own 31**;
  - channel + 0x24 is 1;
  - stock's table pointers are the expected ones.
- **Otherwise:** it counts a refusal and leaves stock's tables.
- **Once per shot:** the request is disarmed after one write.
- **No unbounded output:** if the all-ones encode does not fit FINE's destination, stock's own retry calls the preparation again at a larger scale. That call is not armed and writes stock's tables. The output can never exceed stock FINE's limit, and no allocation or capacity check is bypassed or altered.

### The native choices (IMAGE QUALITY, SHOOTING MENU 1)

Stock IMAGE QUALITY does not store the picker's key. Established by traces `m58-q-clamp-trace*` (preserved):

1. **The picker posts a value only if it is listed.** It posts a value only when stock's per-setting value table lists it. That table is `0x8b51c0`: one pointer per setting at 0xb58580, rows of four words, ended by a 0xffff row. The check is `0x1084ca0` through `0x8b5304`; otherwise stock refuses the change (message 0x839). IMAGE QUALITY's rows are `[value, 0x7ffffffe, JPEG quality, 2 or 3]` for values 0–4.
2. **Apply sets two input fields.** Apply (0x10810bc, case 0x189) runs a key switch (0x1083664, r5 = key) that sets two fields of `ui_input_settings` (0xca2704) through stock setters:
   - JPEG quality +0x5c (0x900cd8: 1 FINE, 0 NORMAL);
   - RAW mode +0x68 (0x900e98: 0 JPEG, 1 RAW, 2 RAW+JPEG).
3. **0x9150a4 composes setting 0x189 from them**, and stock stores 0–4 only.

M58's changes:

| Change | Mechanism |
|---|---|
| Picker | Choices **ULTRAFINE** (key 5) and **ULTRAFINE+RAW** (key 6) after RAW, each record a copy of FINE's and FINE+RAW's with its own label (`fx_menu.quality_choices`) |
| Value rows | Rows `[5, 0x7ffffffe, 1, 2]` and `[6, 0x7ffffffe, 1, 2]` (FINE's and FINE+RAW's) added to IMAGE QUALITY's value table, so stock lets the picker post them |
| Choice | The key switch's common exit (BL 0x9150a4 at 0x10836ec; only the switch's own five branches reach it) goes to `x100t_quality_entry`. Keys 5 and 6 set the fields as FINE and FINE+RAW do, through stock's own setters, and turn the mode on; keys 0–4 turn it off. Stock then composes 0x189 as FINE (0) or FINE+RAW (2) |
| Display | Stock's key translation (0x108e2b0, setting 0x189) reads FINE and FINE+RAW as keys 5 and 6 while the mode is on, so the picker's cursor and the row show ULTRAFINE |
| Persistence | **Global**, as FujiMod's setting is. One word in the settings format 3 header (M57's `reserved_header`, always written 0 and never checked) holds the mode. No set, recipe or C1–C7 carries it. A choice in the picker saves it |

The first design substituted the value at stock's setting write and apply. It never saw keys 5 or 6, because the picker refuses unlisted values before apply (attempts `native-v2-switch-only` and `batch2-clamp`; the RAW-only shots are kept).

### Not changed

- FINE, NORMAL, FINE+RAW, NORMAL+RAW and RAW are stock: mode 0 is byte-identical to stock FINE (`m58-u-off-chart` = `m58-j-fine-chart`).
- The RAW is unchanged: RAF sensor data identical to stock FINE+RAW.
- The RAF's embedded preview keeps stock tables.
- Q and Fn IMAGE QUALITY are not extended. They were not exercised with the mode on.

## Evidence (emulator, final build)

Checker `reports/m58-prov/check.json`; runs `reports/custom-run/m58-q-*`, `m58-u-*`; host tests `tests/test_m58_quality.py`.

| Check | Result |
|---|---|
| Picker | shows the seven choices (`m58-q-page`, screenshots in `sheet-menu.png`); after ULTRAFINE+RAW, IMAGE SIZE stays enabled and the reopened picker sits on ULTRAFINE+RAW |
| ULTRAFINE from the picker | mode on, tables written once, none refused; JPEG all-ones; pixels, tables and size equal the core run (`m58-u-ultra-chart`); only the EXIF time differs |
| ULTRAFINE+RAW | all-ones JPEG; RAF sensor data identical to stock FINE+RAW; RAF preview keeps stock tables |
| NORMAL after ULTRAFINE | mode off; pixels and tables equal stock NORMAL |
| C1 recalled | the global mode stays on |
| Power-off and cold boot | the picker reopens on ULTRAFINE (`m58-q-keep-b`) |

## Measurements (decoded emulator JPEGs, 4896 × 3264)

`reports/m58-prov/quality.json` (`reports/m58_tools/quality.py`). "vs ULTRAFINE" is the luma difference from the ULTRAFINE file of the same shot. "Detail" is the mean squared Laplacian. "Block" is the mean step across 8 × 8 edges over the mean step inside blocks.

| Scene | Quality | Bytes | Of capacity | vs ULTRAFINE (mean abs, PSNR) | Detail | Block |
|---|---|---|---|---|---|---|
| Chart | NORMAL | 3,367,127 | 0.281 | 0.442, 51.0 dB | 3226.4 | 0.895 |
| | FINE | 5,047,960 | 0.421 | 0.261, 53.9 dB | 3233.0 | 0.881 |
| | **ULTRAFINE** | **5,804,895** (+15.0 %) | 0.484 | — | 3230.5 | 0.878 |
| Film scene | NORMAL | 5,807,669 | 0.485 | 0.503, 49.6 dB | 907.1 | 0.852 |
| | FINE | 8,601,874 | 0.718 | 0.250, 54.1 dB | 903.5 | 0.824 |
| | **ULTRAFINE** | **9,924,180** (+15.4 %) | 0.828 | — | 900.4 | 0.818 |
| Every effect | FINE | 9,045,164 | 0.755 | 0.277, 53.6 dB | 433.4 | 0.913 |
| | **ULTRAFINE** | **10,349,711** (+14.4 %) | 0.864 | — | 429.3 | 0.912 |
| Noise texture | NORMAL | 6,878,035 | 0.574 | 7.73, 27.9 dB | 23082.8 | 0.972 |
| | FINE | 10,791,144 | 0.900 | identical | 20674.3 | 0.995 |
| | **ULTRAFINE** | **10,791,144** | 0.900 | — | 20674.3 | 0.995 |
| RAW+JPEG chart | FINE | 1,746,572 | 0.146 | 0.010, 67.9 dB | 3215.1 | 0.865 |
| | **ULTRAFINE** | **1,801,307** | 0.150 | — | 3216.0 | 0.865 |

Readings:

- **Smooth and detailed scenes:** about 15 % larger than FINE for a mean luma change of about 0.25 codes (54 dB PSNR against FINE). Block structure falls slightly (0.881 → 0.878; 0.824 → 0.818).
- **High-entropy scene:** the all-ones first encode does not fit, so stock's retry ladder takes over with stock tables. The saved file is byte-for-byte FINE's (both retried to scale 211). This is the bound working, not a failure. It also matches the manual's warning that file size depends on the scene.
- **RAW+JPEG chart:** the JPEG in RAW+JPEG is smaller for this chart route in both FINE and ULTRAFINE (measured; the cause was not investigated).
- **Crops:** `reports/m58-prov/quality-chart.png`, `quality-scene.png` and `quality-noise.png` show NORMAL, FINE and ULTRAFINE at 3×.

**Cost:** the hook writes 128 bytes once per armed shot. The pass window of an ULTRAFINE chart shot equals FINE's (244 M emulated board instructions) at the 10 k sampling granularity. These are emulated instructions; no physical-time claim is made. Card time and card space are larger in proportion to the bytes.

## Limits and open items

- **EXIF and MakerNote:** stock records FINE (or FINE+RAW); there is no ULTRAFINE tag, so playback and EXIF show FINE.
- **The row shows text:** the SHOOTING row shows the label as text, clipped to "ULTRAFI…" by the row arrow, where stock shows an icon.
- **Q and Fn:** not extended (stock's five values).
- **Other writers:** custom settings and RESET change stock's value only; the global mode stays as chosen in the picker. This is FujiMod's GLOBAL behavior.
- **Cancel:** moving the picker's cursor over ULTRAFINE posts it live, as stock does for every value. Leaving with BACK was not separately exercised.
- **Hardware:** not verified. The emulator's encoder accepts any table, so the encoder hardware's behavior with all-ones tables is not established.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
