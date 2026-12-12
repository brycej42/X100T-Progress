# X100T M69 — virtual Wi-Fi: the MT5931 model under stock X100T 1.11

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B. Experimental emulator only (`m59-experimental/m60`, build 4, tree at 98e18fef), through
`experimental/m63_loader/run.py`. No real network, no radio, no credentials, no external packet. Evidence:
`reports/m69-prov/experimental/qual69w/` (reports, logs, screens).

## 1. What the emulator models

`crates/emulator-parts-wifi` holds the SDIO host (`sdhci.rs`, device name `exr2-sdio`), the MT5931 HIF endpoint
(`mt5931.rs`), a virtual network (`virtual_network.rs`) and a WPA2 authenticator (`wpa2.rs`). The X100T body declares
the `sdio` node with protocol `mt5931`, MAC 02:00:00:00:00:01, a declared 20-byte zero capability reply and 136,640
firmware bytes.

* The network side is **station mode only**: one access point (SSID, BSSID, channel, DHCP lease, gateway, two DNS
  servers, optional NTP, optional WPA2, a TCP relay from one host:port to a host loopback port). There is no client
  (phone or PC) that associates with the camera, and no access-point mode in which the camera's own BSS beacons.
* An unknown command fails the run (`MT5931 command not modeled CID=…`); every accepted command is kept in a 32-entry
  history with its first 16 body bytes.
* `Board.open_camera` (the boot every X100T run uses) passes no access point: `crates/emulator-boot/src/lib.rs:1103`
  sets `access_point: None`. Only `Board.from_inputs` takes one. Giving the X100T a synthetic access point therefore
  needs a change to the experimental emulator (plumbing `access_point` through `open_camera`) and a rebuild. Not done
  in M69; listed in §5.

## 2. Runner support added (read only)

`DEV:<device name>` writes the device's fingerprint into the run report (`Board.native.device_state_values`): it
changes nothing in the device or the guest. `DEV:exr2-sdio` gives the SDIO host state and the MT5931 endpoint (phase,
firmware cursor, command history, station and network state). A first attempt used the wrong name (`sdio-host`,
`m69-w-comm2-wrongkind`, empty) and a second read `device_states` (null for this device, `m69-w-comm2-nullstate`); both
are kept.

## 3. Module initialization: verified from both native wireless menus

| Run | Native path | Module after OK |
|---|---|---|
| `m69-w-comm2` | SHOOTING MENU 5 → WIRELESS COMMUNICATION | phase Configured, firmware cursor **136,640**, 17 commands, `wlan_ready` |
| `m69-w-scan` | SET-UP 3 → PC AUTO SAVE SETTING → MANUAL SETUP → SELECT FROM NETWORK LIST | phase Configured, 136,640, `wlan_ready`, station address 00:08:22:36:07:04 |
| `m69-w-commG` | as comm2, with the M67 plan (mod image e9a1f9b4…) loaded | identical command sequence |

Stock's initialization sequence (both paths): `f2` `c1?` `80?` (capability, answered from the declared reply) `c1`
`06` `28` `31` `13` `f1` `c1?` `c1` `08`×4, then `3a` (WIRELESS COMMUNICATION only) or straight to `15`. Every
command was accepted; no run failed on the module.

## 4. Behavior after initialization

* **WIRELESS COMMUNICATION** (`m69-w-comm2`, `m69-w-commG`): `15 01 01` (activate network index 1), `2b`, `16`
  (80-byte BSS information for network 1; third byte 3), then `15 01 00`, `2b`, `16` (third byte 0), `05` and module
  power-off, within 300 M instructions of the OK. The screen stays on START UP FUJIFILM APP FOR DIGITAL CAMERA AND
  SELECT THE FUNCTION. No beacon-content command (0x1c) was sent. What stock waited for before tearing the network down
  is not established: the model answers 0x15/0x16 with a plain command result and has no access-point events.
* **PC AUTO SAVE manual setup** (`m69-w-scan`): network index 0 (station), two 284-byte scans (`1e`), each answered
  with scan-done and no BSS (no access point configured), then `1f`, `1b`, `16`, `15 00 00`. The list showed one entry,
  **NVRAM WARNING:..**, with a signal icon although the model supplied no BSS. Its source is not identified; it is
  recorded as an emulator-fidelity defect candidate, not as a network.
* Leaving either screen powers the module off (`05`, then a power-off history entry).

## 5. Capability table

| Capability | Status | Evidence |
|---|---|---|
| Module initialization | **verified (experimental emulator)** | §3, three runs |
| Access-point behavior (camera as AP) | **partial**: stock activates network 1 and sends BSS information, then tears it down; no beacon | `m69-w-comm2` |
| Association | **blocked**: no client model; the station path needs an access point `open_camera` cannot pass | §1 |
| Session | blocked (needs association) | — |
| Enumeration | blocked | — |
| Transfer | blocked | — |
| PC registration | blocked | X100T_M69_PC_AUTO_SAVE.md |
| PC AUTO SAVE transfer | blocked | X100T_M69_PC_AUTO_SAVE.md |
| Persistence | not exercised | — |
| Mod compatibility | **verified for initialization**: the M67 plan loaded, same 23 commands, no fault | `m69-w-commG` |

## 6. Authorized integrations

None. No public virtual-access-point support was integrated: the experimental tree already holds the station-mode
model, and access-point mode or a client would be new emulator behavior, not an integration. Nothing was copied.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
