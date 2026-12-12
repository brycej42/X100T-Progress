# X100T M78 — virtual phone (Track A, §11-§13)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, synthetic identities only. No real network association, no physical phone, no camera execution.

## 1. Result

**NOT ESTABLISHED.** The phone now reaches the emulated board. In every variant, though, stock never activates its access point, so none of the acceptance stages is reached: association, DHCP, ARP, TCP, session, enumeration, retrieval, disconnect, repeatability.

The M77 defect, "phone not attachable on `open_camera`", is **fixed** in candidate build 7 (P14).

## 2. Where the phone was lost (§11)

FujiMod at `4ecd0dcc` (build 5) has a `phone` field in two places: the board configuration (`emulator-boot` Options) and `Board.from_inputs`. The `open_camera` builder does not forward it:

* the catalog Camera description;
* `emulator-camera` description, open Request and cache key;
* `emulator-boot` Request;
* `emulator-cli`;
* Python `open_camera`.

A phone given to the runner therefore never reached the board. That is the M77 symptom.

**P14** (`m59-experimental/m78/m78-p14.patch`, 182 lines) threads `phone` and `capability_reply` through those layers:

* each layer refuses them for a non-EXR II body;
* they go into the boot Options and are part of the cache key;
* Python validates them in `open_camera(phone=..., capability_reply=...)`.

The generated schema `catalog/schemas/emulator-camera.generated.schema.json` was not regenerated; that is an open item of P14.

Verified on build 7: the board fingerprint shows the phone attached, phase `Idle`, DHCP `Unconfigured`.

## 3. Candidate builds (§9: independently identified, opt-in)

| Build | Contents | Package sha256 | Selection |
|---|---|---|---|
| 6 | build 5 + P13 | `3f525c0726551ceff4c56500d67f2fb6df485e0487ec5a5240a65dea82f462f6` | `X100T_EXPERIMENTAL_BUILD=6` |
| 7 | build 5 + P14 | `ca2cc4d0c0a47bb1b8cda5752f2925773f2313dc98a95d956b5ffb6d83103566` | `X100T_EXPERIMENTAL_BUILD=7` |
| 8 | build 5 + P13 + P14 | `859c092392272650fd397989ea01d04a5b23fc8cc17f2db643a6e301834fe78b` | `X100T_EXPERIMENTAL_BUILD=8` |

* Builds 4 (default) and 5 are unchanged (5: `d24b69cf…`).
* The build-5 source tree `m77/src` was restored after each candidate build; `git status` there shows only P12.
* The approved emulator `bd5b709e…0ada8` is untouched.

**P13** removes `audio_input_profile` from overlay `x100t-111-browser-camera.json`. The X100T body declares node 25 as `serial-audio-duplex`, while the EXR II audio input requires a `serial-audio-transmitter`. The overlay is therefore refused at both `4ecd0dcc` and origin/main `22341bb0`.

## 4. Approaches (§12)

| Approach | What | Outcome |
|---|---|---|
| A: our runner forwards the phone | P14, build 7; runner `--phone FILE --capability-reply --access-point` | phone attached; stock does not host (§5) |
| B: upstream's board path (`from_inputs` + browser-camera overlay, as a private upstream change's run) | build 6/8 with the overlay | refused. `from_inputs` with the overlay: `unmodeled MMIO read2 at 0xfff5002c`. `open_camera` with the overlay (build 8): `firmware x100t-111 has no power-on settings record for camera settings`. Two upstream defects at this revision. |
| C: adapter (controls copied from an `open_camera` board onto a `from_inputs` board) | `reports/m78_tools/phone_probe.py` | boots to REC and takes native keys; same stock behavior as A |
| D: own phone model | not reached | A and C show that the gap is before any phone traffic, so a phone model would not change the outcome |

## 5. Stock behavior, identical in all variants

**Variants:**

* `m78-p-join`: phone with address only;
* `m78-p-init`: TCP 55740 with the libfuji Init Command Request, 82 bytes;
* `m78-p-none`: no phone;
* `m78-p-noap` and `m78-p-bare`;
* probe 3 (approach C).

**Sequence:** the module downloads its firmware and gets its 15 configuration commands, as in M69. Then SMARTPHONE COMMUNICATION shows START UP FUJIFILM APP. Stock sends, in order:

1. `0x15` BSS_ACTIVATE net 1, `0x2b`, then `0x16` SET_BSS_INFO with body `01 01 03 …`: operating mode 3, SSID length 0, zero BSSID;
2. after the timeout, `0x15` deactivate, `0x2b`, `0x16` mode 0, `0x05` WLAN off, and module power-off.

24 MT5931 commands, and **no `0x1c` beacon**. The model's `hosting()` requires active + mode 2 + beacon, so no network is ever hosted. The UI ends at NOT FOUND (retry).

**Hypothesis (not verified):** stock lacks its Wi-Fi identity or stored access-point profile. a private upstream change's run used storage profile `profile` with camera-settings setup done, and that path is refused here (§4 B). `firmware.json` has `layouts.profiles.x100t-111.sdio_inputs` (MAC `b0:b8:c8:00:ca:fe`, SSID `FUJIFILM-X100T-CAFE`), but no run here could apply it.

## 6. Synthetic identities

| File | sha256 / content |
|---|---|
| `reports/m78-prov/network/phone.json` | address `02:00:00:00:00:02`, TCP 55740 with the libfuji Init Command Request (82 bytes), name `X100T-SYNTH-PHONE` |
| `reports/m78-prov/network/phone-join.json` | address only |

libfuji is MIT (Daniel Cook); only the published request layout was used, as data.

## 7. Next

* Make the browser-camera overlay boot on X100T: needs the audio node fix (P13) plus a power-on settings record for camera settings.
* Or find which stored setting makes stock send mode 2 and the beacon. Run that before any phone-side work.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
