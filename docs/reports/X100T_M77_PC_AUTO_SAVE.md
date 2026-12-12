# X100T M77: PC AUTO SAVE (virtual)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Status: NOT COMPLETE

**PC AUTO SAVE is not complete:** no destination was registered and nothing was imported. The camera never reported CONNECTION LOST in these runs because it never connected.

## What exists

FujiMod main has a virtual PC on the virtual access point (`pc` in the `access_point` mapping; a private upstream change merged; itsties). It answers PC AUTO SAVE discovery and registration and bridges native clients. The host-side import client (a private upstream change) is open and not in main, so build 5 does not contain it.

## Run `m77-w-pcset` (build 5, stock, synthetic access point with PC `SYNTHETIC-PC`)

| Step | Observed |
|---|---|
| SET-UP 3 row 2 | PC AUTO SAVE SETTING: SIMPLE SETUP / MANUAL SETUP (`SET UP CONNECTION TO DESTINATION PC (NETWORK LIST OR DIRECT INPUT)`) |
| MANUAL SETUP | SELECT FROM NETWORK LIST / ENTER SSID |
| next 4 s with that list open | the board's supply turned off: `power hold FFF88084 bit 0 released for 100000 ticks` |

PLAYBACK 3's PC AUTO SAVE row stays greyed while no PC is registered (`m77-w-pbmenu`, `m77-w-smart`).

## Not established

- **Why the supply turned off.** The run had no capability reply. The browser-camera overlay supplies a 20-byte zero `capability_reply`, which `open_camera` does not take.
- **The network list scan.**
- **Password entry** (stock keyboard; a private upstream change concerns another body's OTA path).
- **Registration and import.**

## Next action

1. Repeat on the `from_inputs` path with the overlay's capability reply.
2. Choose SELECT FROM NETWORK LIST, then enter the synthetic passphrase.
3. Only then attempt registration.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
