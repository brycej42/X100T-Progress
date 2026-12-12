# X100T M68 — shooting controls: status table

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C of M68, summary. Details: X100T_M68_ISO_EXPOSURE.md, X100T_M68_FOCUS_ND_VIEW_MODE.md,
X100T_M68_EXTENDED_TONE_NR.md. Experimental emulator only, stock X100T 1.11 driven through catalog controls and stock
menus. No camera.

| control | path exercised | reached | status |
|---|---|---|---|
| ISO (L 100 … 4000) | MENU → ISO popup | EXIF ISO and brightness | **verified (stock)** |
| Auto ISO (AUTO1–3) | MENU → ISO popup → AUTO2 | ISO 320 chosen in M | **verified (stock)** |
| Program | dials A / A | EXIF program 2 | **verified (stock)** |
| Aperture priority | aperture ring | EXIF program 3, camera-chosen shutter | **verified (stock)** |
| Shutter priority | shutter dial | EXIF program 4, camera-chosen aperture | **verified (stock)** |
| Manual | both | EXIF program 1; brightness 1/15–1/500 | **verified (stock)**; above 1/500 the emulator renders wrongly (emulator defect) |
| Exposure compensation | EC dial ±2 | EXIF bias ±2, brightness | **verified (stock)** |
| Metering | — | EXIF metering 5 in every run; PHOTOMETRY is SHOOTING MENU 4 | **observed, not changed** |
| ND filter | SHOOTING MENU 2 row 0 | field 0 → 1, picture darker, EXIF unchanged | **verified (stock)** |
| Focus ring (MF) | focus selector M, ring ±steps | MF distance mark 0.1–3 m | **verified (stock): input and indicator** |
| VIEW MODE | button ×4 | VIEWFINDER ONLY, LCD ONLY, eye-sensor mode; eye field 1/0 | **verified (stock): mode cycle** |
| Eye sensor | — | declared sensor, no approach simulated | **not exercised** |
| HIGHLIGHT TONE | SHOOTING MENU 2 row 3 | field and pixels | **verified (stock)** |
| SHADOW TONE | row 4 | field; flat field has no shadows | **partial: field only** |
| NOISE REDUCTION | row 5 | field; pixels unchanged on the noiseless field | **partial: field only** |
| Fn / Q assignments | rows FUNCTION (Fn) SETTING and EDIT/SAVE QUICK MENU seen in the menu walk | — | **not exercised** |
| Silent mode, shutter type, self-timer, interval | seen in the menu walk | — | **not exercised** |

## What M68 added

No mod shooting control was implemented. On the X100T, stock already provides ISO, Auto ISO, the exposure modes, EC,
ND and MF through its own dials and menus, and all of them are now verified end to end on the experimental emulator.
FujiMod's X70 ISO work (a private upstream change) fills a gap the X100T does not have. Extended tone/NR, the one candidate mod shooting
feature, is blocked on the dependency in X100T_M68_EXTENDED_TONE_NR.md.

NO CAMERA EXECUTION.
