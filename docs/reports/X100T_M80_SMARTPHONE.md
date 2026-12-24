# X100T M80 — smartphone connection (Track E, upstream a private upstream change)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. No real wireless network was used. **Classification: UNEXERCISED.**

## Status

* **The phone model.** Upstream's virtual phone (a private upstream change, on FujiMod main as `db4dcc22c`) is a station that joins **the access point the camera serves**, as a phone joins it for the companion app. It is in builds 5–9 (`Board.open_camera(phone=…)`).
* **The X100T does not serve one.** M78 found that X100T 1.11 stock firmware never hosts an access point in the emulator: the camera-side AP setup stops before beaconing. That M78 finding has not changed. With no access point there is nothing for the phone to join.
* **Upstream.** Upstream main has no X100T smartphone test.
* **M80 work.** M80 put its time into Tracks A–C and did not reopen the access-point bring-up.

| Stage | M80 |
|---|---|
| Authentication and association | not reached |
| DHCP, ARP, TCP | not reached |
| PTP session | not established |
| Enumeration, retrieval, disconnect | not reached |

No claim of a smartphone connection is made.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
