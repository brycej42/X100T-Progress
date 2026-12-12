# X100T M77: smartphone communication (virtual)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Status: NOT ESTABLISHED end to end

- The camera starts WIRELESS COMMUNICATION and waits for the app.
- With no phone attached, it reports NOT FOUND.
- **No phone could join on the X100T path in M77.** FujiMod main has a virtual phone (fujimod a private upstream change's content, `emulator-parts-wifi-network/src/phone.rs`), but only `Board.from_inputs` accepts it. `Board.open_camera`, the camera-builder path our runner uses, has no `phone` option.
- So DHCP, ARP, TCP and transfer to a phone are not exercised, and no byte-for-byte transfer is claimed.

## Isolation

Every value is synthetic (`reports/m77-prov/network/access-point.json`):

- SSID `X100T-SYNTH-AP`;
- BSSID `02:00:00:00:00:01`, a locally administered address;
- 192.168.4.0/24;
- host name `synthetic.invalid`;
- passphrase `synthetic-pass`.

The access point exists only inside the emulator. `local_port` is a loopback port of the emulator process. No real network was joined, no phone was paired, and no packet left the machine.

## Run `m77-w-smart` (build 5, stock)

| Step | Observed |
|---|---|
| PLAYBACK MENU | opened on ERASE; 12 downs reach WIRELESS COMMUNICATION (PLAYBACK 3, after DISP ASPECT; PC AUTO SAVE below it, greyed) |
| OK | ui_mode 7; `WIRELESS COMMUNICATION / START UP FUJIFILM APP FOR DIGITAL CAMERA AND SELECT THE FUNCTION`; the SDIO host's clock control goes from 0 to 3 (the MT5931 is clocked) |
| about 8.8 s later | `NOT FOUND / PLEASE CHECK THE APP AND SELECT THE FUNCTION AGAIN`, with the Wi-Fi icon |
| BACK | back to playback (ui_mode 4) |

## Next action

Run `Board.from_inputs(configuration_id='x100t-111', overlays=('x100t-111-browser-camera',), access_point=..., phone={'address': ...})`. The configuration and its overlay exist in main. Either the runner gains that path, or upstream adds the phone to `open_camera`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
