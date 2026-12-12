# X100T M69 — PC AUTO SAVE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B. Experimental emulator only; synthetic identities only (none were needed: no access point was
configured); no real computer, router or network. Evidence: `reports/m69-prov/experimental/qual69w/`.

## Native menus (verified)

| Path | Screen | Run |
|---|---|---|
| SET-UP 3 row 2 PC AUTO SAVE SETTING | SIMPLE SETUP, MANUAL SETUP; SET UP CONNECTION TO DESTINATION PC (SIMPLE BUTTON OPERATION) | `m69-w-pcset` |
| → SIMPLE SETUP | PUSH WPS BUTTON ON Wi-Fi ROUTER UNTIL LAMP ON…; CONNECT BY PIN CODE; BACK CANCEL | `m69-w-pcset` |
| → MANUAL SETUP | SELECT FROM NETWORK LIST, ENTER SSID; (NETWORK LIST OR DIRECT INPUT) | `m69-w-manual` |
| → SELECT FROM NETWORK LIST | a scan; the list (below) | `m69-w-scan` |
| PLAYBACK MENU 3 PC AUTO SAVE | grayed: no destination registered | `m69-w-playmenu` |

`m69-w-manual` stayed on MANUAL SETUP and the camera turned itself off (`supply off: power hold FFF88084 bit 0
released`), as stock AUTO POWER OFF does in an idle menu. Kept as a failed attempt; `m69-w-scan` repeats it with OK.

## Scan

SELECT FROM NETWORK LIST initializes the module, activates the station network (index 0) and sends two 284-byte scans
(0x1e). With no access point configured the model answers each with scan-done and no BSS. The list nevertheless shows
one entry, **NVRAM WARNING:..**, with a signal icon. Its origin is not identified; it is an emulator-fidelity defect
candidate and was not selected.

## Status

| Step | Status |
|---|---|
| Native menus, SIMPLE SETUP, MANUAL SETUP, network list | **verified (experimental emulator)** |
| Scan through the module | **verified** (stock commands accepted; no BSS offered) |
| Association to a synthetic access point | **blocked**: `open_camera` passes no access point (`emulator-boot/src/lib.rs:1103`) |
| PC registration | **blocked**: needs association plus the PC AUTO SAVE host protocol; not specified in any source M69 holds, not invented |
| PC AUTO SAVE transfer, byte verification | **blocked** |
| Persistence of a registration | not exercised |
| Mod compatibility | initialization identical with the plan loaded (`m69-w-commG`) |

## Next steps

1. Plumb `access_point` and `capability_reply` through `open_camera` in the experimental tree (opt-in, rebuild), then
   select a synthetic SSID from the list and record the association, the DHCP lease and the first TCP connection the
   camera opens through the relay.
2. Only with a documented protocol: a loopback destination that registers and receives files, compared byte for byte
   with the card.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
