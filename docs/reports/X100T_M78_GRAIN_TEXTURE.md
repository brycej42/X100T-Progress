# X100T M78 — GRAIN TEXTURE (Track D, §22-§23)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Desk analysis of upstream source; nothing integrated. The inventory entry stays BLOCKED.

## 1. Result

**NOT INTEGRATED.** Upstream now defines "texture" as an engine constant, not a user setting.

## 2. Upstream at the private upstream repository `<private rev>` (`lib/grain` (private source), `film-grain/README.md`)

* `x70_grain.h` defines two textures over one engine:
  * `X70_GRAIN_TEXTURE_FUJIMOD 0`, "the 3 x 3 template";
  * `X70_GRAIN_TEXTURE_X100VI 1`, "the five-tap template of the X100VI 1.31";
  * `X70_GRAIN_TEXTURE_COUNT 2`.
* `FM_GRAIN_TEXTURE_FEATURE_KEY 311` is described as a "shared feature identity for bodies that expose an existing texture row". It is not a menu row on EXR II bodies.
* The engine is split into `grain.c`, `field.c`, `plane.c`, `status.c` and `grain_row.S`. It gains a zoom parameter, and strength units depend on the texture (X100VI sixteenths, FUJIMOD eighths of a luma code of sd).
* The GRAIN EFFECT settings section is `{"roughness": off | weak | strong | auto, "size": small | large}`. The README says a section that still saves `"texture"` "is rejected as unknown". The user-facing TEXTURE option was removed upstream.

## 3. Why not integrated

* **Different engine.** Our GRAIN EFFECT is Taylor Chapman's 3×3 engine as adapted in M44/M46 (`adapted/taylor/grain`). Upstream's FUJIMOD texture runs in the new engine with zoom and new units, so it is not byte-identical to ours.
* **Photographs would change.** Swapping engines changes every grain photograph. §42 requires preserving features, and expected outputs may not be regenerated to hide a change.
* **Nothing to expose.** There is no documented user option and no stock X100T row. Inventing one is out of scope: the M70 rule "no option names are invented" stands.

## 4. What integration would take

* Replace `adapted/taylor/grain` with upstream `lib/grain` (local-use source, no license: §45).
* Re-qualify every grain run as an intended change, with new expected outputs reviewed.
* Measure the X100VI LARGE field memory (`x70_grain.h` line 73) against the lease.

None of this was done in M78.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
