# X100T emulator infrastructure review

*FujiMod emulator by Jake Teton-Landis and contributors. X100T research by Bryce Joles.*

2026-11-10. Our emulator is pinned at `8ecd0309ec`, with local changes in `.tools/x100t-dev/fork`. Upstream reference `499993934d`.

## Known X100T emulation issues

| Issue | Upstream fix? | Finding |
|---|---|---|
| Shots at ISO 2500 and above stop at `0xfff30004`, written by `0x93802c` | No commit models it | BLOCKED. Still unmodeled at the reference |
| Host crash in long English menu and shot sessions | Not identified | UNKNOWN |
| Sepia tint field `0x54c` | Not modeled upstream either | BLOCKED |
| Face result, charge bank, graphics control 2 | `d63b3106` completes face requests with declared empty results | RESEARCH ONLY: our board has its own declared model |

## NAND and checkpoints

| Feature | Ours | Upstream | Use |
|---|---|---|---|
| NAND and card export | `--save-media` writes `nand.bin`, `card.bin`, `packet.txt`; runs restart from them | Same idea plus typed resource views (`1db8c139`, `0b63ee76`) | Already used for cold boot, power cut and persistence tests |
| Board checkpoint | `board.checkpoint()` and `restore_checkpoint()` exist at our pin | Exact device checkpoints (`84a23762`, `0c40a983`) | **Measured** (`reports/checkpoint-probe`): boot 7.6 s, checkpoint 0.19 s, restore 0.19 s. A replay after restore matched hash and instruction count (866,000,000) exactly |
| NAND across a cold power cycle | Media file round trip | `2f005255` keeps chip inputs | RESEARCH ONLY |

A simulated NAND restore is not a physical recovery procedure.

## SD

EXR II storage uses the shared `sdhci` host (`crates/emulator-exr2-storage/src/construct.rs`). Upstream changed it: CMD7 deselect and CMD3 in Stand-by (`a2c3710a`), status latching gated by enables (`fce41df0`), and the clock gate (`86f225af`).

Our directory listing and startup behave as tested, and none of those sequences appear in our runs. Not ported. Porting needs a native rebuild and the full regression.

A working X70 SD boot is not evidence for X100T SD boot.

## USB

Upstream has a local USB owner, mount fencing, ff80 handling, XP4 SD and USB registers (`8772c307`, `4edd8eb2`, `c3e775b5`, `7aceface`, `11dcd254`). Reusable for a future USB safety study. No camera connection is authorized, and none was made.

## Recommendation

Use checkpoints for test setup before porting anything: the measurement shows restore is exact on our pin. Port upstream device changes only with an X100T issue they fix.
