# X100T M78 — SMOOTH SKIN EFFECT (Track E, §26-§27)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Measured cost and design fit; not integrated. No menu row, no run.

## 1. Result

**NOT INTEGRATED. Feasible within the memory budget.**

## 2. Source (the private upstream repository `<private rev>`, local use only)

| File | sha256 |
|---|---|
| `lib/smooth-skin/smooth_skin.c` (private source) | `e37367778f6f8c74ebf19b512cc615834990b2e9b8fc259346ab9cf4cfe62bfa` |
| `lib/smooth-skin/smooth_skin_row.S` (private source) | `aa8a2d485db465e042f94f3e4340f879629984e1dd4946191bedffd4bc4ceddc` |
| `lib/smooth-skin/include/x70_smooth_skin.h` (private source) | `0325f2b4f95f3efaaf7b8ea979dde562bfa088c09fe26549034f262030f4ba1e` |

* **Behavior:** OFF, WEAK and STRONG; it softens fine luminance texture on still JPEGs and leaves RAF files unchanged.
* **Method:** an edge-preserving split of the luma into a base and three detail bands at quarter resolution. Each band is damped by per-band gains indexed by a local-variance gate. The gains are fitted to X100VI conversions; the tables are `x70_smooth_skin_gains[2][3][64]`.
* **Placement:** lib/still-passes order 180, before GRAIN EFFECT. The X100VI smooths in the same image-processor module that applies grain (README).
* **Band dependency:** row y reads rows y−19 … y+19.
* **Width:** EXR II maximum width 4896.

## 3. Cost on our build (measured, scratchpad compile)

Same compiler and flags as our mod: armv7r, Cortex-R4, ARM, soft float.

| Object | -O2 | -Os | -Oz |
|---|---|---|---|
| `smooth_skin.c` text | 3,928 B | 3,452 B | 3,436 B |
| `smooth_skin_row.S` | 1,296 B | — | — |

**Code:** about 4,748 B at -Os. The final plan `plan-m78` has 16,108 B of headroom, so after SMOOTH SKIN about 11,360 B would remain.

**Per-shot scratch:** `struct x70_smooth_skin_scratch` at 4896 width is 95,240 B. That comes from the pass lease, as VIGNETTE's tables do; there is no new full-resolution buffer (§6). The quarter-resolution rings are about 1.9% of a 4896-wide luma plane.

## 4. What integration needs (not done)

* A band driver that supplies the ±19-row context, or a whole-plane call (our passes run on the full plane after the encoder's window, as clarity does).
* A setting:
  * not in FX_LIMITS's 22 entries, so it would be a global value like VIGNETTE's (value 23) or a new settings-format field;
  * stored per recipe only if C1-C7 room exists (B-17).
* Order before grain and after chrome, matching upstream.
* A walkthrough of every option through native input, if it is ever exposed (§44: not in the default menu while incomplete).
* Provenance: the private upstream repository carries no license, so this is local use only and redistribution is not established (§45).

**Why not in M78:** VIGNETTE took the effect-integration slot (X100T_M78_VIGNETTE.md). SMOOTH SKIN needs the band driver, which is new code with its own qualification. It is listed in the original-extension candidates for M79.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
