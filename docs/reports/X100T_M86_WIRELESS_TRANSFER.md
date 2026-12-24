# X100T M86 — Photos sent to the phone

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Build 12, virtual phone, loopback only. "Identical" means every byte equals the file on the card.

## 1. RESIZE IMAGE FOR SMARTPHONE OFF: the file itself

| Photo | Firmware | Bytes | Arrived |
|---|---|---:|---|
| Standard FINE 3:2 | stock | 5,811,932 | **identical** |
| The same photo | mod | 5,811,932 | **identical** |
| 65:24 | mod | 3,594,410 | **identical** |
| Every effect | mod | 10,136,869 | **identical** |
| ULTRAFINE | mod | 9,121,046 | **identical** |
| 17:6 | mod | 3,473,657 | **identical** |
| Taken with a recipe | mod | 3,383,005 | **identical** |
| Synthetic, just under the limit | stock | 12,287,000 | **identical** |

## 2. RESIZE ON (stock's default): a smaller copy

| Photo | Firmware | Copy sent | Shape kept |
|---|---|---|---|
| 3:2 | stock | 1776 × 1184 | yes |
| Every effect, 3:2 | mod | 1776 × 1184 | yes |
| ULTRAFINE, 3:2 | mod | 1776 × 1184 | yes |
| 17:6 | mod | 2048 × 1536 | **no, cropped to 4:3** |
| 65:24 | mod | 2048 × 1536 | **no, cropped to 4:3** |

**Found: the added ratios are cropped.** Stock knows three shapes. Any other is copied as 4:3, 2048 × 1536, so a 65:24 photo arrives as its
center only. The saved photo is not harmed. Use RESIZE OFF for the added ratios. Recorded as B-29, with the stock table and the three places
that read it.

## 3. The 12,288,000-byte limit

| Photo size | What stock does |
|---:|---|
| 12,287,000 bytes | Sends it whole |
| 12,289,000 bytes | Refuses with **CANNOT BE TRANSMITTED**, then ends the session |

This mod's ULTRAFINE cannot reach the limit: its buffer holds at most 11,985,408 bytes, and the largest photo recorded is 10,791,144.
Upstream's larger-file transfer (a private upstream change) is therefore not needed here and was not adopted.

## 4. Interruptions

| Case | Result | Afterward |
|---|---|---|
| BACK pressed on the camera during a transfer | Stops at 4,000,000 bytes; the phone is told | Next photo is taken normally |
| Phone leaves during a transfer | Stops at 4,000,000 bytes | Next photo is taken normally |
| No phone nearby | The camera waits on its connection screen; BACK returns to playback | Normal |
| No other network in range | The camera shows the same screen but never broadcasts; BACK returns to playback | Normal |
| Two transfers in one session | Both arrive identical | Normal |

Every shortened file is reported as an error and never counted as a photo.

## 5. PC AUTO SAVE

**Works on build 12**, tested with stock firmware sending photos that the emulated camera made earlier with the mod. The mod image itself
was not booted for this test. All traffic stayed inside this computer.

| Test | Result |
|---|---|
| Upstream's own test, unchanged | Pass |
| Six files from a card to the registered PC | **6 of 6 identical**: five JPEGs of 1,025,762 to 6,293,470 bytes and one RAF of 33,398,784 bytes |

The phone's 12,288,000-byte limit does not apply here: the RAF is larger. Log: `reports/m86-prov/phone/pc-auto-save.log`. M81's six-file test
was added to build 12's source for this run only and then removed; the source hash matched afterward.

It is a separate stock feature from the phone, and from upstream's own sync application. None of the three proves another.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
