# X100T M86 — Emulator builds

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. All builds are local. Nothing was contributed upstream.

| Build | Source | Use in M86 |
|---|---|---|
| Approved emulator | unchanged | The reference for every photo comparison |
| 10 | FujiMod, M81 | RAW CONVERSION, framing |
| 11 | openfugaku-tools 20f74bcc + B-22 | Framing, movie; preserved unchanged |
| 12 | build 11 + the wireless network name (B-24) | Smartphone, movie |

## 1. Why build 12 was needed

The camera would not start its access point because the emulated camera had no network name in its stored settings. Build 12 supplies one.
It also needs one other network in range, which the test inputs supply (X100T_M86_SMARTPHONE.md, section 3). The change is 568 lines of patch, mostly the virtual phone's plumbing
(`reports/m86-prov/experimental/m86-src12.patch`).

## 2. Does build 12 behave like build 11?

**Yes, exactly.** The same 18 workflows were run on both, with the same inputs:

| | |
|---|---|
| Workflows | stock boot, mod boot, menus, one photo, three photos, playback, RAW CONVERSION, film bracket, dynamic range bracket, auto power off, power switch, seven shutter speeds |
| Saved files | 21 of 21 **byte-identical**, one RAF included |
| Screens | 189 of 189 **identical** |

`reports/m86-prov/build12/compare.json`.

## 3. Which build is primary

**Build 12 is the primary experimental emulator from now on.** It does everything build 11 does with the same result, and adds the
smartphone. Builds 3 to 11 are kept unchanged.

It is **not** a replacement for the approved emulator, which stays the reference for photo comparisons, stacks and task timing.

## 4. B-22

The local patch is **still needed**. It stops a screenshot from hanging after the camera powers itself off. Upstream's head `89faf62994`
still takes the screenshot without checking power, and its Python interface has no way to ask. Builds 11 and 12 carry the patch.

## 5. Speed

Instruction-cache timing stayed off in every comparison, so times on screen are not a prediction of the camera's speed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
