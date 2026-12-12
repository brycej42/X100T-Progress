# X100T M76: EXR II reconciliation (Track G)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. No Deep Research, no external communication, no private source copied.

## Index (X100T_EXR2_RESEARCH_INDEX.md/.json, 33 → 35 assets)

| # | Asset | Status | Applicability |
|---|---|---|---|
| 34 | X100T stock keyboard engine (init 0x107c714, dispatch 0x107b2c4; wireless state 0x24) | INSPECTED | REFERENCE ONLY: it takes no caller buffer and runs only inside the wireless application (X100T_M76_NATIVE_KEYBOARD.md) |
| 35 | X100T menu list framework as a text-entry controller | RUNTIME VERIFIED | target: RENAME RECIPE (X100T_M76_RECIPE_NAMING.md) |

## Matrix (X100T_EXR2_COMPATIBILITY_MATRIX.md)

The **Text entry** row keeps REFERENCE ONLY for the X70 keyboard and now records the X100T's own route: its menu list framework.

**The aspect row is unchanged (SEMANTICALLY EQUIVALENT, M75).** M76's three ratios use the same encoder window. The crop locator shows they are centered and that stock 3:2 is pixel-identical to M75 (X100T_M76_ADDITIONAL_ASPECTS.md).

## Limits

- No new cross-body match was attempted.
- No address was transferred from another body.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
