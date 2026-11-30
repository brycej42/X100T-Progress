# X100T milestone 18: architectural semantics audit

*X100T research and development by Bryce Joles.*

2026-11-12. Decoder/ISA coverage. Data `reports/m18-prov/decoder_coverage.json`. **The M17 11-fixture oracle does not make the decoder complete.** No camera.

## Decode reality

Of 3,228,868 decoded words, the most frequent "mnemonic" is `andeq r0,r0,r0` (559,462 — i.e. `0x00000000` zero/padding words) and other conditional `and*`/`svc*` variants — these are **data misdecoded as code**, concentrated in the resident-module resource region (`0x130000`, mostly data). So raw decode coverage overstates code: a large fraction of "instructions" are data. This is why the effective-address analysis restricts to real memory-access mnemonics and why data words overwhelmingly classify UNKNOWN (harmless, sound).

## Address-bearing instruction coverage

| Class | Count | M18 transfer |
|---|---|---|
| `ldr/str` (byte/half/word) immediate & register-offset | modeled | effective-address + width |
| `movw/movt/mov/add/sub/and/lsl/adr/bl` | modeled | value transfer |
| **LDM/STM family** (`ldm` 10,477; `stm` 2,912; `stmda`/`ldmib`/… hundreds) | **not individually modeled** | each element access → **UNKNOWN** (sound, not skipped) |
| `ldrd/strd` | counted (width 8); element split not modeled → bounded conservatively |
| Thumb/Thumb-2 | not present (ARM state) | n/a |

**Any effective-address-bearing instruction without a sound transfer function yields UNKNOWN** — never silently skipped (the LDM/STM multi-access forms are the main such class).

## Oracle

The independent reference decoder cross-checks the synthetic fixtures (`tests/test_m17_controls.py`, `test_m18_controls.py`). It is not claimed complete for the whole firmware; it bounds the fixture subset.
