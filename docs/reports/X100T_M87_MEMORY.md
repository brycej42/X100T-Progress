# X100T M87 — Memory rules and what was refused

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **No new memory was used.** The mod stays inside the 327,680-byte experimental allocation, its existing 64 KB state area, and the
lease stock grants for each photo. **NO SAFE REGION VERIFIED** still holds: that the emulator lets the mod use these addresses says
nothing about a camera.

## 1. Where each new feature keeps things

| Feature | Memory while running | On the card |
|---|---|---|
| CUSTOM SETTINGS BKT | stock's own three capture records | 4 bytes in the settings file |
| Names for C1–C7 | 256 + 128 bytes of the state area | text in `SETTINGS.JSN` |
| Favorite warning | none; reads what is loaded | nothing |
| Phone copies | none; changes two answers stock asks for | nothing |
| VIGNETTE in RAW CONVERSION | 11,528 bytes inside the image, already there for photos | nothing |
| FILM ROLL | 80 bytes of the state area | 9 + 24 bytes in the settings file |
| FRAMING STYLE | a 112-byte packet on stock's stack | 1 byte |

## 2. Requests that did not fit, and were refused

| Wanted | Needs | Why not |
|---|---:|---|
| HALATION in RAW CONVERSION | 503,168 bytes | No lease exists then, and no buffer is known to be free for the whole conversion |
| CLARITY in RAW CONVERSION | 377,088 bytes | The same |
| Upstream's coarser grain store | 101,696 bytes | More than the free part of the allocation |

None of the three was worked around with an undocumented address or a lower quality version. The camera menus gray nothing out for these two during a conversion; the
effect is simply not applied, as in M86.

## 3. Checks at build time

An image that passes its end, overlaps a state block, or runs into the state area is refused by the builder (`src/x100t_dev/memory_layout.py`). Every
combination of the four menu switches was checked for setting number conflicts (`tests/test_m87_shooting.py`).

## 4. Balance

In the five long sessions 247 photos took 247 leases and returned 247. None was skipped. The mixed session of 36 photos took 30 and returned 30 (X100T_M87_ENDURANCE.md).

The strict readers from M86 (`reports/m87_tools/instruments.py`) refuse to call a run balanced if a counter is missing, zero, or from a failed run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
