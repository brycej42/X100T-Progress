# X100T milestone 34: why the emulator refuses movie recording (Gate 6)

*X100T research and development by Bryce Joles. The rule evaluated is FujiMod's `warp.rs` `start()` (Jake Teton-Landis, GPL-2.0; pinned fork `8ecd0309`, read only; re-expressed as data checks in `reports/m34_tools/movie_warp.py`, not copied as code).*

2026-11-19. Stock only. The refusal was never overridden.

**Method.** A read-only MMIO watch recorded all 56 writes to the warp block (0xFFF65000–0xFFF6514C, catalog `warp`) from DRIVE → movie through S2. The register file at the refusal was rebuilt from the last write to each offset, and every condition of `start()` was evaluated on it.

| Check | Result |
|---|---|
| DMA/stream enables, row pitch | pass |
| mode ≤ 2 (0), 0x40 = 0x44 = 4096, 0x4C = 0x10001, widths even, output ≤ destination, pitches | pass |
| **0x24, 0x30, 0x48 must be zero** | **fail**: 0x24 = 0, **0x30 = 0x00040004** (written at 0x9394d0), **0x48 = 0x03E003E0** (written at 0x9395a4) |

Geometry: source 4352×3264 (pitch 9,888 bytes) → destination and output 2560×1920 (pitch 5,120).

**Label.** Movie recording programs two warp registers (0x30 and 0x48) that FujiMod's packed422 warp model does not implement. The model refuses rather than guess, so this is an **emulator model gap**, not a firmware fault. The pair 0x3E0/0x3E0 and 4/4 look like a grid or step setting; that reading is unverified.

FujiMod #377 (AVC decoding) concerns playback and does not address this.

Movie stays **NOT-EXERCISED**. Card eject cuts the modeled supply, as in M32, and was not rerun. Wi-Fi: see `X100T_M34_UPSTREAM_AND_WIFI.md` (NOT-EXERCISED).

Tests: `test_movie_refusal_is_the_nonzero_0x30_and_0x48` and `test_warp_evaluator_against_a_model_passing_file`. The evaluator passes a file the model accepts and fails exactly on the 0x30 write.
