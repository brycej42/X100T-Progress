# X100T M78 — NOISE REDUCTION (§30)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Desk analysis. The inventory entry stays BLOCKED (B-02).

## 1. Upstream: tho160's a private upstream change (draft, head `e88948eeade0`)

The PR is titled "port aspect-ratio and noise-reduction". Its research note `research/x100t-111/noise-reduction-port.md` (read locally) records, by static analysis and builds only:

| Symbol | X100T 1.11 | Graph node |
|---|---|---|
| `ui_noise_reduction_menu_node` | `0xaad404` | `UI_MENU_KIND_REC/31` |
| `ui_noise_reduction_menu_children` | `0xaa00b0` | `REC/31.children` |
| `ui_noise_reduction_menu_records` | `0xaa9dc4` | `REC/31.records` |
| `ui_noise_reduction_q_node` | `0xa8e5e0` | `UI_MENU_KIND_QUICK/31` |
| `ui_noise_reduction_q_children` | `0xaaeb84` | `QUICK/31.children` |
| `ui_noise_reduction_q_records` | `0xa84e60` | `QUICK/31.records` |

* **Menu nodes:** both nodes report setting 366 (`UI_SETP_NR`) and 5 stock rows, −2 to +2. The X100T node is 44 bytes, with children at +32 and records at +36.
* **Key tables:** cfgdata key tables `0x143768c`, `0x1437914` and `0x14359d8` sit uniformly `0x11590` below the X70 addresses.
* **Open in a private upstream change:** no walkthrough ran. The note marks as a hypothesis that "the X100T develops through the same NR stages as the X70".

## 2. Ours

* M73 (X100T_M73_NOISE_REDUCTION.md) found the X70 named-mode stage words programmed on the X100T, and that the ISO 3200 second color pass matches the X70 note.
* The experimental still model retains, but does not apply, spatial-filter words `0x04`-`0x34` (B-02). An NR −3/−4 row could be added through a private upstream change's addresses, but its photograph could not be shown to differ from −2 in the emulator. A level whose output cannot be checked is not exposed (§44).

## 3. Decision

* Not integrated.
* a private upstream change's addresses are recorded as a reconciliation item (X100T_M78_UPSTREAM_RECONCILIATION.md).
* Unblock condition unchanged: an emulator model of the spatial filter, or camera evidence.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
