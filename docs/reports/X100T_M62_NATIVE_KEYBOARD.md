# X100T M62: native keyboard invocation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: BLOCKED.** The contract is traced. No hosting route stays inside the brief's limits.

## 1. Evidence

- `reports/m62_tools/keyboard_callers.py` → `reports/m62-prov/keyboard-callers.json`: static BL/B callers and literal words over every resident unit of X100T 1.11.
- `reports/m62_tools/keyboard_sites.py` → `reports/m62-prov/keyboard-sites.txt`: Capstone disassembly of the call sites and of init.
- The M61 map: engine, fields and the routes driven through WIRELESS NAME and EDIT FILE NAME (`X100T_M61_NATIVE_KEYBOARD.md`).

## 2. Invocation contract (static)

| Item | Finding |
|---|---|
| Init `0x107c714` | Takes no arguments. Clears its buffer (`memset`, `0x19` bytes, from an `ldr r5` literal). Reads setting `0xb1` (the length, capped at `0x19`) through `0x8a092c`. Reads string setting `0xb0` through `0x8a096c` into its own buffer |
| Callers of init | `0xfe4eb0`, `0xfe4fa0`, `0xfe8164`, `0xfe84c8` |
| What each caller does before init | sets the app state halfword `0x15eeb9c + 0x98` = `0x15eec34` to `0x24` or `0x2b`; sets the cursor byte `0xca00b8 + 0x14b0` = `0xcbc568` to 9; draws `0x927` |
| Dispatch `0x107b2c4` | Takes no arguments |
| Callers of dispatch | `0xfe7110`, `0xfe81e0`, `0xfe8580`. On exit they write a flag of 1 at `+0xc124` |
| Handler tables | literals at `0x136d794` / `0x136d798` |
| Family | every caller is inside the wireless/text app `0xfe4000`–`0xfe9000` |

**Consequences:**
- There is no caller-supplied buffer, length or completion callback.
- The text source and destination are the stock settings `0xb0` (string) and `0xb1` (length). The M61 SET route showed these are what WIRELESS NAME / EDIT FILE NAME store.

## 3. Approaches A–D

| Approach | What it needs | Verdict |
|---|---|---|
| A. Call init and dispatch from a mod row | The foreign app state `0x24`/`0x2b` at `0x15eec34`, the wireless app's draw and key loop, and settings `0xb0`/`0xb1` as the text store | violates "do not alter real wireless configuration" and "do not save a recipe name into the wireless name or file-prefix fields". Rejected |
| B. Enter the stock wireless/text app, intercept SET and restore the setting | Writes settings `0xb0`/`0xb1`, even if only briefly, and depends on restoring them on every exit path, including power loss | same violation; also not atomic. Rejected |
| C. Redirect the `0x8a092c` / `0x8a096c` setting reads for one session | Hooks the generic settings accessors, which every owner of those settings uses | too broad; it is the kind of bypass the brief excludes. Not attempted |
| D. A new keyboard | — | forbidden ("Do not implement a new keyboard") |

**Ties' implementation** (a private upstream change, `d236c995f7`): permission unknown and absent locally. Not used.

## 4. What would unblock it

- A stock text-entry owner whose store is not a wireless or file-name setting. None was found among the four callers.
- Or explicit permission to use a temporary, separately owned setting slot. No such slot is known on the X100T.

## 5. Unchanged

- No mod code.
- No setting was written.
- No run was made beyond M61's stock routes.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
