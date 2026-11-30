# X100T milestone 21: mutable-pointer / write-set progress (Gate 7)

*X100T research and development by Bryce Joles.*

2026-11-12. Continued only after the census gates closed. **No camera.** Builds on `X100T_M20_WRITER_PROVENANCE.md`.

## Status

The writer-provenance taxonomy (M20) stands: **"no writer found ≠ immutable."** M21 does not promise to reduce UNKNOWN.

| Writer class | Coverage |
|---|---|
| direct CPU store | visible (EXACT base) |
| indirect CPU store | base TOP → UNKNOWN |
| call side effect / callback | unresolved → havoc, UNKNOWN |
| interrupt-context writer | OPEN by construction (vectors unresolved offline) |
| DMA / external master | OPEN by construction (PHYSICAL-BLOCKED) |

## M21 census effect on the residual

The end-to-end census raised the UNKNOWN site count to 559,864 (of 645,926), because the full oracle population includes block/coproc/data-as-code sites whose bases are overwhelmingly TOP. This is **sound uncertainty**, the correct outcome when asynchronous/indirect/DMA writers cannot be excluded — not a regression to be optimized away.

## Closed-world

No mutable object reaches CLOSED_WORLD; only read-only firmware regions are IMMUTABLE_FIRMWARE_PROVEN. Unknown memory is never classified safe because no writer was found. Full-program write-set fixpoint remains OFFLINE-REMAINING and is capped by DMA/interrupt openness.
