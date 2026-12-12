# X100T M77: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Budget

The budget stays at 327,680 bytes:

- spill disabled;
- no new regions;
- no new buffers (§35-§36).

| Plan | Code bytes | Headroom | Hooks | Install writes | Rows | Blob SHA-256 |
|---|---|---|---|---|---|---|
| M76 plan-final | 307,012 | 20,668 | 12 | 125 | 136 | `77edf692...28d5b8` |
| M77 plan-name (first naming plan) | 307,908 | 19,772 | 12 | 125 | 136 | `427499b1...` |
| M77 plan-name2 (final, numbering fix) | 307,940 | 19,740 | 12 | 125 | 136 | `433a78fa73ac89a122632b6582407ef4ee5b698f1a2c91b9cad389f7bba718db` |

**NAME RECIPE costs 928 bytes of code.** Static data is two words and a 25-byte name buffer in the recipes unit's existing static area.

## Upstream memory items

| Item | Class | Note |
|---|---|---|
| a private upstream change (timer task stack) | ADAPTABLE | Our settings tick also parses JSON on the timer task. The deepest frame was not measured in M77. Next action: measure it with a stack watermark run. |
| a private upstream change (effect arena) | INCOMPATIBLE | It would add a shared arena; we keep no new regions or buffers. |
| a private upstream change | RESEARCH ONLY | build refactor; another body's performance pass |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
