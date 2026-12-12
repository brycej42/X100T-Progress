# X100T M69 — smartphone communication

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B. Experimental emulator only; no phone, no real network. Evidence:
`reports/m69-prov/experimental/qual69w/`.

## Result: not accepted

Acceptance needs a real session and a byte-verified transfer. Neither was reached: association is the first blocked
step.

## Native paths exercised

| Path | Screen | Run |
|---|---|---|
| SHOOTING MENU 5 row 6 WIRELESS COMMUNICATION, OK | START UP FUJIFILM APP FOR DIGITAL CAMERA AND SELECT THE FUNCTION; BACK CANCEL, HELP | `m69-w-comm`, `m69-w-comm2` |
| SET-UP 3 → WIRELESS SETTINGS | GENERAL SETTINGS, RESIZE IMAGE FOR SMARTPHONE 3M (ON), PC AUTO SAVE SETTINGS | `m69-w-settings` |
| PLAYBACK MENU 3 → WIRELESS COMMUNICATION | PLEASE ENSURE THAT FUJIFILM APP FOR DIGITAL CAMERA HAS BEEN INSTALLED…; OK EXIT | `m69-w-playmenu` |

On WIRELESS COMMUNICATION the camera loads the module (136,640 bytes), activates network index 1 and sends its BSS
information, then tears the network down and powers the module off within 300 M instructions while the waiting screen
stays up (X100T_M69_VIRTUAL_WIFI.md §4). The X100T is the access point here; the emulator has no access-point mode and
no phone that could associate. A phone client would also need the application protocol, which M69 does not invent.

BACK from the waiting screen returns to shooting (`ui_mode` 7 → 3). A second BACK in shooting cycles the display
information; one of those states has no active LCD scanout (`no active scanout output` on the screenshot, the run
itself continues). This is the display cycle, not a wireless fault.

## Mod compatibility

With the M67 plan loaded (image e9a1f9b4…, `m69-w-commG`) the camera issued the same 23 module commands and showed the
same screens.

## What would unblock it

1. An access-point mode in the MT5931 model: beacon emission for the camera's BSS, the events stock waits for after
   0x15/0x16, and a virtual client station.
2. A virtual phone that speaks the camera application protocol, built from a documented source only.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
