# X100T M79 — playback of added aspects (Track C; a private upstream change)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Emulator only: pure stock (stage A) runs with card files prepared on the host, plus static reading of the firmware. **Classification:** the cause is verified in the emulator; no correction was made (deferred). The camera was not exercised (B-01).

## 1. Result

Stock playback classifies a frame by the **size of its decoded main JPEG**, taken from the JPEG's SOF marker. It looks that size up in a **61-row size table**. Every added size except M 4:3 is missing from that table. For such a frame stock:

* shows the pixel size (for example `4896x1808`) instead of the RAW and quality icons;
* greys RAW CONVERSION;
* refuses RESIZE (CANNOT EXECUTE) and CROP.

The RAF beside the JPEG is stock geometry and is not consulted for this.

Neither Exif nor the RAF is the cause. Patching only the SOF height of a genuine 3:2 JPEG reproduces every symptom; patching only its Exif dimensions does not.

a private upstream change (open, 2026-12-11) reports the same three symptoms from a physical **X-E2S** on 1.11. It is a sibling EXR II body; its table was not examined. a private upstream change item 1 (film-simulation icons of added films in playback) is outside this track and **unexercised**.

## 2. Card-file experiments (stock only)

The variants were made on the host from M78's own FINE+RAW JPEGs. Each was placed on the card beside a stock RAF (`reports/m79_tools/playback_variants.py`; files in `reports/m79-prov/playback/`, summary `variants.json`).

| Run | JPEG | Info display | PLAYBACK MENU |
|---|---|---|---|
| m79-c-j32 | genuine 3:2 (4896×3264) | RAW L F icons | opens on RAW CONVERSION (selectable) |
| m79-c-j6524 | genuine 65:24 (4896×1808) | `4896x1808`, no RAW or quality icon | RAW CONVERSION greyed |
| m79-c-j32-exif1808 | 3:2, Exif 0xa003 set to 1808 | RAW L F | RAW CONVERSION selectable |
| m79-c-j32-sof1808 | 3:2, main SOF height set to 1808 | `4896x1808`, no RAW icon | RAW CONVERSION greyed, cursor on ERASE |
| m79-c-j6524-sof3264 | 65:24, main SOF height set to 3264 | RAW L F | RAW CONVERSION selectable |
| m79-c-j6524-exif3264 | 65:24, Exif set to 3264 | `4896x1808`, no RAW icon | — |
| m79-c-j32-alone | 3:2 without its RAF | L F (no RAW) | — |

The two genuine files differ only in Exif 0xa003, IFD1 0x202 (thumbnail length) and the main SOF height. No maker-note field names the aspect.

## 3. Firmware (static reading)

* **Size table:** `0x1390bc0`–`0x1390e9c` in x100t-111. It holds 61 rows of (width, height, class), where the class is 0 = 4:3, 1 = 3:2, 2 = 16:9 and 3 = 1:1. It ends with (−1, −1, 4) = unknown. A dump is in `m59-experimental/m79/size-table.txt`; coverage in `reports/m79-prov/playback/size_table_coverage.json`.
* **Reader routine:** entry at `0x10616f4`.
  * It reads the playback image's width and height as halfwords at `0xcbd164 + 300 / 302`.
  * Type words 1 and 3 return 1, and so does a size under 640×480.
  * It then calls `0x106e890` and uses that result unless it is 4.
  * Otherwise it searches the table (MOVW/MOVT `0x1390bc0` at `0x1061868` / `0x1061888`) and switches on the class at `0x10618dc`.
  * It returns at `0x1061930`.
* **Not proven statically:** that the RAW CONVERSION, RESIZE and CROP gates call this routine. The card-file runs above establish the behavior; the linkage is inferred.

**Coverage of the added sizes:**

| Size | In the table |
|---|---|
| L 65:24 4896×1808, L 4:3 4352×3264, L 5:4 4080×3264 | no |
| M 65:24 3456×1280, M 5:4 2880×2304 | no |
| **M 4:3 3072×2304** | **yes** (class 0) |
| S 65:24 2496×920, S 4:3 2224×1664, S 5:4 2080×1664 | no |
| L 17:6 4896×1728, L 2.35:1 4896×2080, L 7:6 3808×3264 | no |
| M 2.35:1 3456×1472, S 2.35:1 2496×1064 | no |

All nine stock sizes are present.

Only L 65:24 was exercised. The other sizes are inferred from the table and are **unexercised**.

## 4. RAW CONVERSION, CROP and RESIZE with aspects

* **3:2:** all three complete (M78; M79 `m79-a-resize-32`).
* **L 65:24:** RAW CONVERSION is greyed; RESIZE answers CANNOT EXECUTE (`m79-a-resize-6524`, screenshot `s13.png`); CROP refuses (M78). This is stock behavior for an unlisted size. The supply-off M78 saw afterwards is stock AUTO POWER OFF (`X100T_M79_B20_POWER_STATE.md`).

## 5. Correction (not made)

The size must not be spoofed as 3:2: the brief forbids it, and it would mislabel the frame. A correct fix extends stock's table with the added sizes and their true classes, through a hook at the table search (`0x1061868`), while preserving real geometry.

Even then, the stock RAW CONVERSION, RESIZE and CROP code paths would still need checking for an unlisted class (4) before they could be enabled. That work needs:

* a new hook and its data in the mod region;
* the native walkthrough of each playback operation;
* tests.

It is ranked for M80 (`X100T_NEXT_MILESTONE.md`).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
