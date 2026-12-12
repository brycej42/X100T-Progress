# X100T M65: framing guideline contract

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track E. **Status: contract not established; GOLDEN RATIO not implemented** (as the brief requires: only after the stock contract).

## 1. What was established (static analysis and experimental build 4, stage A, stock)

| Part | Address | Finding |
|---|---|---|
| Setting | 0xe2 | FRAMING GUIDELINE; read handler 0x8a7020 |
| Storage | 0xc97ae4 + 0x1710 × set + 0xcd | one byte per settings set; set 0 live at 0xc97bb1 |
| Writer | 0x8af8b8 | writes the choice (3 for GRID 24, observed by watch) |
| Apply | 0x1084c08 | calls 0x8a090c (→ 0x8b4560), then 0x107df0c(0x50, setting), which posts event 0x50 |
| Copies | 0xbde66c, 0xc992a0, 0xd02864, 0xd074d4 | moved only by memcpy 0x9c3034 / 0x9c3038 |

Runs `m65-e-frame1` to `-4` (`m59-experimental/m60/qual65/`, copied to `reports/m65-prov/experimental/`):
- GRID 24 was set, then live view ran for 150 M instructions with read watches on the byte and its copies.
- **No live-view routine read it.** Only the memcpy pair touched it.

## 2. Conclusion

- The overlay is not drawn from the stored byte directly in the modes reached. It is driven by event 0x50, whose consumer was not found.
- As in M64, no guideline was seen in live view. The display-content mode that would show it is still unknown.

## 3. GOLDEN RATIO

Not implemented, and no placeholder was added. It needs:
- the consumer of event 0x50;
- the overlay plane it draws on;
- a fourth picker choice.

**Next step:** trace the event queue from 0x107df0c to the handler of 0x50, then watch the overlay plane.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
