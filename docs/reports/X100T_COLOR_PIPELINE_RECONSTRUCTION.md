# X100T color pipeline reconstruction

*FujiMod imaging model by Jake Teton-Landis and contributors; hue stage by Christopher Rudmin; per-channel curves by MariMul. X100T research by Bryce Joles.*

2026-11-10. Native X100T processing under emulation, compared with upstream's EXR II model. **No camera measurement.**

## Stages, in order

| Stage | Registers (still bank `FFF44000`) | X100T stock | Upstream model | Label |
|---|---|---|---|---|
| Brightness gain | `0x304`–`0x32c`, 22 points | Film-dependent | Bezier table on mean brightness | X100T values VERIFIED THROUGH EMULATION |
| Matrix | `0x400`–`0x414`, signed 13-bit | Film-dependent | 3×3 | Same |
| Tone curve | `0x508`–`0x53c`, 14 words = 28 points; widths `0x500`, `0x504` | **One set per film**, all channels | `Film::update` passes one curve to all three channels on EXR II | VERIFIED THROUGH EMULATION |
| Chroma matrix | `0x604`, `0x608` | Film-dependent | 2×2 on Cb/Cr | Same |
| Luma bands | `0x640` bounds, `0x644`–`0x654` shift and gain | Film-dependent | 5 bands | Same |
| Hue stage | `0x500` bit 12, `0x544`–`0x55c` | Off for every film except Sepia | Gain on Cb/Cr magnitude | `X100T_HUE_STAGE_EVIDENCE.md` |
| Unknown field | `0x54c` | Sepia only: `0x1f880088` | Not modeled | INFERRED tint, BLOCKED |
| Second film block | `FFF19400`–`FFF19654`, with another 14-word curve at `0x19508`–`0x1953c` | Film-dependent | Live view or preview, by upstream's split | Purpose UNKNOWN for X100T |

90 registers vary with the stock film across the 11 picker rows. They fall in `fff441`, `fff443`, `fff445`, `fff194` to `fff196` and a few others (`reports/film-bank2`).

## Per-channel tone and Classic Negative

| Question | Finding | Label |
|---|---|---|
| Does X100T stock program separate R, G, B curves? | No. Each film writes one 14-word set per block | VERIFIED THROUGH EMULATION |
| Does the EXR II still law support them? | Upstream's EXR II path applies one curve to all channels. Its per-channel law is X-T20's (`2d7d37e6`) | UPSTREAM SOURCE FACT |
| Does X100T hardware have unused per-channel registers? | Not found | UNKNOWN |
| X30 Classic Negative by RGB curves (Discord lead) | X30 is EXR II as well; no source was available to us | Not reviewed |
| Isolated experiment | **Not run**: without a per-channel register to drive, it would only test our own software model | BLOCKED |

The adapter's Classic Negative remains an approximation through matrix, chroma and the combined curve. Nothing here moves it toward X100VI output.

## Stock films unchanged

No imaging code changed this milestone. Stock film output is unchanged by construction; the regression in `X100T_TEST_OPTIMIZATION_REPORT.md` reruns stock films against earlier recordings.

## Classifications

- **Native X100T processing**: the register values above, from unmodified stock.
- **Reconstructed EXR II processing**: upstream's integer film law in our emulator pin.
- **Imported reference data**: the hue stage fit (X-E2S). Not applied.
- **Approximations**: the adapter's added films. Labeled as approximations.
