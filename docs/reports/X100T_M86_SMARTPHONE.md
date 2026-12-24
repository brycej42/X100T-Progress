# X100T M86 — Virtual smartphone (B-24 resolved in the emulator)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. **A virtual phone joins the emulated X100T and receives photos.** Everything ran on this computer's loopback address. No radio,
no real phone and no outside network was used.

## 1. What was wrong

* M78–M85 blamed a missing Wi-Fi Direct mode in the emulator. **M86 correction: that was wrong.**
* The camera's saved settings in the X100T emulator profile had **no network name**. Stock then never opens its access point.
* Upstream found and fixed this for the X100T (tools a private upstream change). With a name in the profile **and one
  other network in range**, the same stock menu opens a network and the phone joins (section 3).

## 2. Build 12

Build 11's source plus two upstream changes: a private upstream change (a virtual phone that can be attached to a camera, merged) and a private upstream change (the network name,
open). Built offline from cached source, package SHA-256 `95d21805b07a01ca12c321817fb74714816bae40a00e86d035dba8adc3fba232`. Builds 3–11
are untouched. The phone client is adapted from Chris Rudmin's (a private upstream change).

## 3. Controls and stages

Two things must be true before stock opens its own network. Both were missing before M86.

| Run | Camera's own network name | Another network in range | Phone | What stock does |
|---|---|---|---|---|
| `m86-ph-b7-ap` (build 7) | **no** | yes | no | Sets up no network, then turns the radio off |
| `m86-ph-no-ap` | yes | **no** | yes | Names its network, **never broadcasts it** |
| `m86-ph-nothing` | yes | no | no | The same |
| `m86-ph-no-phone` | yes | yes | no | **Broadcasts** and waits |
| `m86-ph-full` | yes | yes | yes | Broadcasts, the phone joins, the photo arrives |

"Broadcasts" is read from the emulated radio: the access-point mode and a beacon carrying FUJIFILM-X100T-0001.

* The second condition is probably a gap in the emulated radio's channel scan, not a rule of the camera: with nothing to find, the scan never
  completes. That cause was not traced.
* Build 7 differs from build 12 in more than the name, so the first row supports the cause without isolating it alone.

Stages seen in a complete transfer: menu, access point, phone joins, address, connection, listing, size, parts, end, back to playback, next
photo taken normally.

## 4. Behavior worth knowing

* The camera's accept question closes by itself after roughly 30 virtual seconds. A run that waited longer shows a clean timeout
  (`m86-ph-fine`), not a fault.
* A refused, shortened or abandoned transfer is reported as an error by the client and never counts as a photo
  (`tests/test_m86_companion_phone.py`).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
