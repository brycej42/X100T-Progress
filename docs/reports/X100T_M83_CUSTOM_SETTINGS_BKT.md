# X100T M83 — CUSTOM SETTINGS BKT (Track I)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification: fields **VERIFIED (static)**; design **DEFERRED**. Nothing was added to the DRIVE menu.

## 1. Fields (`reports/m83_tools/static_checks.py`, `reports/m83-prov/static/checks.json`)

Checked against the verified X100T 1.11 image (`stock_image.load('x100t-111')`), ARM words only:

| Claim (a private upstream change, itsties) | Result |
|---|---|
| DRIVE menu root `menu_tree_roots[0x77]` | **0x00a9f944**: the root table at 0xb5929c holds it at index 0x77 in the image itself |
| DRIVE root node | words at 0xa9f944: 0x77, 7, **0x248**, 9, 0, 0, 0, 0, children 0xaae6cc, records 0xaaec4c, 0x187, 0, 0x75f |
| CONTINUOUS setting 0x248 | the root node's setting word is 0x248 |
| still-stage capture counter +0x16BC | two halfword loads of `[X + 0x1680, #0x3c]`: 0x11c0fac (which limits the count to 9999) and 0x118cba0 |

Not checked in M83: AE BKT 0x1c8, ISO BKT 0x21b, WB BKT 0x21e, ADV. 0x252, FILM SIMULATION BKT 591 and SHADOW TONE
row 0x1d.

## 2. Existing bracketing evidence

M74 established FILM SIMULATION BKT natively: three frames per press, each pixel-identical to its single shot, and
persistence across a stock power cycle (X100T_M74_FILM_BRACKETING.md). A CUSTOM SETTINGS BKT would add a DRIVE row
whose three frames take their settings from three custom slots (C1–C7) instead of three films.

## 3. Minimal design (deferred)

* **Menu:** a cloned leaf under root 0xa9f944, through the existing menu ABI, as upstream's `drive.c` clones stock
  leaves. It needs its own setting id and a stock-valid drive value.
* **Capture:** per frame, apply custom slot k before the still stage reads its settings, keyed on the capture counter
  +0x16BC. Restore the user's settings after the third frame or on any abort.
* **Blockers:** no verified hook point yet between the frames of a bracket for applying a whole custom slot, and the
  restore on abort (power off, card full, half-press release) is undesigned. Deferred to M84.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
