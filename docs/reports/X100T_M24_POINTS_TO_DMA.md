# X100T milestone 24: bounded points-to & DMA (Gate 5)

*X100T research and development by Bryce Joles.*

2026-11-12. Attempt to shrink UNKNOWN safely — honestly. **No camera.** Data: `reports/m24-prov/points_to_dma.json`.

## Bounded points-to

- **Resolved (already counted):** loads whose base is an EXACT address in a read-only resident region resolve to the image word (immutable-firmware points-to, M18+). These are the NO_OVERLAP effects.
- **Dominant residual:** LOADED_POINTER / BASE_TOP — pointer loaded from MUTABLE RAM. Resolving these needs a full-program write-set fixpoint (every writer of each mutable global), which is OFFLINE-REMAINING and bounded by DMA/interrupt openness.
- **Safe shrink this milestone: NONE claimed.** No mutable-global base was newly PROVEN to target outside the candidate, so no UNKNOWN was converted to NO_OVERLAP. Converting UNKNOWN→NO_OVERLAP without a sound write-set proof is forbidden.

## DMA descriptors

Controllers: NAND 0xFFF52000, SD 0xFFF44000/0xFFF48000, Imaging 0xFFF53000, USB 0xFFF54000/0xFFF55000. Descriptor **contents** (source/dest/size/flags) live in RUNTIME RAM, not in the static image; destinations are caller-supplied, so the descriptor format cannot be decoded from static bytes (no concrete descriptor is present). Candidate exclusion is **NOT PROVABLE offline**: no DMA master is proven to exclude or to target [0x4d0000,0x640000) → all stay UNKNOWN / PHYSICAL-BLOCKED. SD `|0x40000000` = software non-cache alias (verified as software); physical alias identity UNKNOWN.

## Verdict
Bounded points-to resolves only immutable-firmware loads (already counted); mutable-global and DMA pointers stay UNKNOWN/PHYSICAL-BLOCKED. **M24 shrinks no UNKNOWN unsoundly.** The residual is sound uncertainty.
