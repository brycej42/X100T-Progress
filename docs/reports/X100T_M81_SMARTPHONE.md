# X100T M81 — smartphone communication

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Code reading of build 10's MT5931 model and M78's command trace. No real wireless network.

**Classification: BLOCKED.** The first divergence is identified; no phone connection is claimed.

## First divergence

* M78 (`X100T_M78_VIRTUAL_PHONE.md` §5) recorded the X100T's smartphone flow: `0x15` BSS_ACTIVATE on network 1, `0x2b`, then `0x16` SET_BSS_INFO with body `01 01 03 …`: **operating mode 3**, SSID length 0, zero BSSID. After its timeout, stock deactivates, sets mode 0, turns WLAN off and the UI shows NOT FOUND. No `0x1c` beacon is ever sent.
* Network 1 is the MT5931's P2P network ("AIS, P2P, BOW", `mt5931.rs:91`). In MediaTek's operating-mode enumeration, 2 is ACCESS_POINT and 3 is the P2P device role: stock starts Wi-Fi Direct discovery and waits for a peer, rather than serving an access point at once.
* Build 10's model treats a network as hosted only when active, mode 2 (`OP_MODE_ACCESS_POINT`, `mt5931.rs:90`) and beaconing (`hosting()`, line 108). The virtual phone joins only a hosted network (`network_hosted` on `0x1c`). Mode 3 is stored and nothing answers it.

So the block is in the module model (an unmodeled P2P device / group-owner negotiation), not in the phone. M78's hypothesis (a missing stored AP profile) is superseded by this reading. Not yet confirmed by a build 10 run.

| Stage | M81 |
|---|---|
| Authentication, association, DHCP, TCP, PTP | not reached |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
