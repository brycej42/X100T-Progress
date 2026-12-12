# X100T M62: MONOCHROMATIC COLOR and GRAIN TEXTURE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05.

| Feature | Status |
|---|---|
| MONOCHROMATIC COLOR | **NOT IMPLEMENTED**; static evidence only |
| GRAIN TEXTURE | **not added**: our existing grain already exposes size |

## 1. The reported registers (static)

Tool: `reports/m62_tools/mono_registers.py`. Output: `reports/m62-prov/mono-registers.json`, log `reports/m62-mono-registers.log`.

- Each of `0xFFF4454C`, `0xFFF44560` and `0xFFF44564`–`0xFFF44574` appears **exactly once** in X100T 1.11.
- Each appears as the middle word of a 12-byte entry `{1, address, block offset}`.
- The entries belong to a register descriptor table at `0xb5ee60`–`0xb5ef50`. It covers `0xFFF44530`–`0xFFF44578` (offsets `0x30`–`0x78`) and continues to the next block at `0xFFF44600`.
- 53 distinct words of `0xFFF44400`–`0xFFF446FF` appear as literals.

**Conclusion:**
- The named registers are ordinary members of a whole-block register map. No routine specific to monochrome color was identified.
- The table does not say which offsets carry warm/cool or green/magenta. The X100T has no stock monochromatic color adjustment that could be compared against.

**Remaining work:**
1. Find the table's consumer and the block's role in the still pipeline.
2. Confirm in the approved emulator that a write to one of these registers during a MONOCHROME capture changes captured pixels.
3. Only then design the control.

The upstream report (a private upstream change) notes that MONOCHROME stays gray in the emulator. Pixel verification may therefore need a model the emulator does not yet have. Upstream code: permission unknown, absent locally; not used.

## 2. GRAIN TEXTURE

- The X100T has no stock GRAIN TEXTURE.
- Our grain effect (Taylor Chapman's engine, adapted M43) already exposes size:
  - `FX_GRAIN_SIZE` in the recipe key `grain_size` (`mod/x100t_fx_recipes.c:88`);
  - consumed by the still pass when it generates grain for captured pixels (`mod/x100t_still_effects.c:421`).
- A separate GRAIN TEXTURE control would duplicate it. Per the brief ("only if it affects captured pixels", "do not inflate the inventory"), none was added.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
