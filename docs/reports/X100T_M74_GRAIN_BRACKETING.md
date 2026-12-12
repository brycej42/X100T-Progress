# X100T M74 — grain bracketing

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track D. **Status: not implemented. Its semantics are not established, so the prompt's condition for building it is not met.**

## What exists

* **Stock X100T 1.11 has no grain setting.** Its DRIVE menu has the following brackets (`m74-x-drive`); none varies grain:
  * AE
  * ISO
  * FILM SIMULATION
  * WHITE BALANCE
  * DYNAMIC RANGE
* **The mod's GRAIN EFFECT is a mod effect.** It is a roughness and a size on the FILM EFFECTS page, applied by mod code after stock's development (X100T_M43_NATIVE_GRAIN.md). It is not Fujifilm's GRAIN EFFECT and does not implement GRAIN TEXTURE.
* **FILM SIMULATION BKT varies only the film.** Per frame the still pass receives the film value from the bracket slots, and the mod's effect values are read from its own settings, the same for every frame. `m74-b-g-fbkt-chrome` (X100T_M74_BURST_EFFECTS.md) carries one effect setting into all three frames.

## Why it was not built

A grain bracket would need a per-frame grain value that stock does not provide. The candidates are:

* overriding the effect value per bracket frame, which needs the frame index at the mod's hook;
* or repurposing a stock bracket, such as replacing the film variation.

| Unknown | Status |
|---|---|
| Whether the mod's still hook can tell which bracket frame it is processing | Not traced. FilmMode differs per frame, but no frame counter has been located at the hook. |
| Where three grain values would be chosen | No stock menu row exists. A new picker would be a new setting and a new persistent identifier, which M74 does not authorize. |
| What "bracket" should mean for grain: roughness only, size, or both | Undefined. No Fujifilm reference exists for the X100T. |

Building it would mean inventing all three. The prompt forbids representing grain size or bracketing as GRAIN TEXTURE, and forbids fabricating functionality, so nothing was built.

## Next experiment, if wanted

1. Trace the bracket frame index at the mod's still entry.
2. Read 0x1101 (sequence 1–3) from the maker-note builder's source field. That field is recorded per frame (`m74-f-*`: 1, 2, 3).
3. Then decide on a semantics explicitly, for example three roughness levels, before writing any code.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
