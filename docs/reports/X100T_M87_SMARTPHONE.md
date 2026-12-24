# X100T M87 — Photos sent to the phone

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. Experimental build 12, the virtual phone of tools a private upstream change and a private upstream change (Chris Rudmin), loopback only. No real phone or network.
Geometry is in X100T_M87_WIRELESS_GEOMETRY.md; this report is about the transfer itself.

| Question | Answer | Class |
|---|---|---|
| Reduced copies keep the photo's shape | All nine ratios at L, M and S | **VERIFIED (emulator)** |
| Original files arrive identical | Four in M87, eight in M86, no difference in any byte | **VERIFIED (emulator)** |
| ULTRAFINE | Original identical (M86); reduced copy 1776 × 1184 (M87) | **VERIFIED (emulator)** |
| Several photos of different ratios | Three in one session, twice; a fourth connection fails in stock too | **VERIFIED (emulator)** |
| Cancel on the camera | Stops at 120,000 bytes, the phone is told, the same photo or the next one then sends whole | **VERIFIED (emulator)** |
| Reconnect and return to shooting | Works; the next photo saves normally | **VERIFIED (emulator)** |
| Files above 12,288,000 bytes | Stock refuses them. This mod's largest possible JPEG is 11,985,408 bytes | **VERIFIED (emulator)** |
| PC AUTO SAVE | Not run in M87. In M86 six files arrived identical, with stock firmware sending; the mod image was never booted for it. It sends files as they are, on its own path, which M87 did not touch | **DEVELOPMENT-ONLY (M86, stock firmware)** |
| A real phone and Fujifilm's own app | not used | **UNEXERCISED** |

## Limits

* The virtual phone speaks the camera's protocol but is not Fujifilm's application.
* Transfer speed says nothing about a real camera.
* Upstream's larger-file transfer (a private upstream change) is not needed and was not adopted.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
