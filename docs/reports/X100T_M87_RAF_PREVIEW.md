# X100T M87 — The approved emulator and film RAF previews (B-28)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **Result: HOST-ONLY.** The fault and its fix are proven on this computer, in the decoder's own code. The approved emulator is
**unchanged**.

## 1. The fault

Stock reads a RAF's preview JPEG starting 20 bytes early. Those bytes are zero. The approved emulator's decoder removes at most 16
and then refuses the file: "JPEG marker prefix is invalid". The stop is in the emulator, not in stock or the mod.

## 2. The fixture

`m59-experimental/m87/approved-raf`: the approved decoder source and a corrected copy, compiled as two small programs and given the same
bytes. The correction follows a private upstream change (tho160): remove exactly the 20-byte lead stock uses.

| Input | Approved | Corrected |
|---|---|---|
| Previews from six RAFs as stock reads them: stock film, added film, after a film change with RAW+JPEG, 65:24, 7:6, an older build | refused, 6 of 6 | **decoded, 6 of 6** |
| The same previews without the lead | decoded | decoded, same result |
| 1, 4, 8, 12, 15 or 17 zero bytes and other malformed files | refused | **still refused** |

## 3. Promotion

**Not promoted.** A full corrected emulator could not be built: some of its Rust packages are not on this computer, and nothing was
downloaded. Experimental build 12 already contains the fix, and every M87 RAW CONVERSION run uses it.

Needed to promote: a full offline build, its loader tests, and the approved regression repeated on it. B-28 keeps its M86 state: the cause
is known, builds 10 to 12 convert, and the approved emulator keeps the fault.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
