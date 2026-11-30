# X100T hue stage evidence

*Hue stage model by Christopher Rudmin (FujiMod PR #241). FujiMod by Jake Teton-Landis. X100T research by Bryce Joles.*

2026-11-10. X100T 1.11, `FPUPDATE.DAT` SHA-256 `8c84b29e…f3dd3d`. Unmodified stock under emulation unless marked. **No camera measurement exists for X100T.**

## Upstream model, as read (UPSTREAM SOURCE FACT)

Source: `crates/emulator-imaging/src/film.rs` and `crates/emulator-exr2-isp-output/src/still.rs` at `499993934d`.

| Question | Answer |
|---|---|
| Enable | `FFF44500` bit 12 (`HueStage::from_still`, offset `0x500` of the still bank at `FFF44000`) |
| Parameters | Bank 0 vector `0x544`: Cr low, Cb high, signed 10 bits. Width `0x548 & 0x7ff`. Bank 1 vector `0x550`. Bytes `0x55c`: bits 0–4 and 16–20 |
| Law | Gain = `sqrt(cos²(p)·b0² + sin²(p)·b1²)/16 + window·max(0, 1 − |d − 3°|/15°)`, with `d` the hue `atan2(Cr, Cb)` minus bank 0's axis and `p = d + 41°`. Window = `0.45 × (1.7 if bank 1 is zero, else 1) × (width/515)^2.5`. Bank 0 zero: no axis, gain `b1/16` everywhere |
| Where | After the luma-band gain: `f = band gain`, then `f = f × gain >> 10`, and Cb, Cr are multiplied by `f` |
| Chroma direction | Unchanged: both components share one gain |
| Luma | Unchanged |
| Numerics | Q10 gain from `rint(g × 1024)`; Cb, Cr clamped to −512..511 before; output clamped 0..255 |
| When | Read at every still START |
| Calibration | X-E2S 1.11, 118 patches per setting, median error 0.01, with the Partial Color red factory banks. Called "an approximate fit… not a recovered law" |
| Matrix and tone | The matrix and the single tone curve come before; the stage acts in Cb/Cr after them |

## X100T path

| Step | Finding | Label |
|---|---|---|
| Register routing | Descriptor table at `0xb5edd4`: 12-byte entries `(register, field offset, count)` for `FFF44500` to `FFF44578`, then `FFF44600`. Same layout as X70 at `0xb5bdd4` | VERIFIED IN ORIGINAL FIRMWARE |
| Source | A working buffer: each register takes the field at its listed offset. The routine filling the buffer was not traced | UNKNOWN |
| Code writers | No `movw`/`movt` pair for `FFF445xx` on either body: only the descriptor path writes them | VERIFIED IN ORIGINAL FIRMWARE |
| Selection | Film chosen by stock's picker; stock reports film value `fsim` before each shot | VERIFIED THROUGH EMULATION |

## Values stock writes, per film

One fresh unmodified boot per picker row, one shot each, every register written through the shot. Evidence: `reports/film-bank2/stepsNN/writes.json`.

| Picker row | `fsim` | Film | `FFF44500` | `0x544` | `0x548` | `0x54c` | `0x550`–`0x558` | `0x55c` |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | PROVIA | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 1 | 3 | Velvia | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 2 | 1 | ASTIA | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 3 | 13 | Classic Chrome | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 4 | 12 | PRO Neg. Hi | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 5 | 11 | PRO Neg. Std | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 6 | 7 | Monochrome | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 7 | 9 | Mono + Ye | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 8 | 8 | Mono + R | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 9 | 10 | Mono + G | `0x31110111` | 0 | 0 | 0 | 0 | 0 |
| 10 | 5 | **Sepia** | `0x31111111` | 0 | `0x200` | `0x1f880088` | 0 | `0x00100010` |

VERIFIED THROUGH EMULATION: **bit 12 is clear and the hue bank is zero for every color and monochrome film. Only Sepia enables the stage.** ISO 200 and 1600 runs also left the bank zero (`reports/iso-trace/regs2-*`).

## Applying the upstream model to X100T values

REPRODUCED MEASUREMENT, by hand from the formula above:

- Color and mono films: the stage is off, so the output is identical by construction.
- Sepia: `0x544` is zero, so the model takes its no-axis branch: gain `b1/16 = 16/16 = 1.0` at every hue, Q10 `1024`, and `f × 1024 >> 10 = f` exactly. Output identical.

**Porting the stage would change no stock film on X100T.** It is not ported (`X100T_UPSTREAM_EXR2_AUDIT.md`).

## The field the model does not read

Sepia also writes `0x54c = 0x1f880088`, which the upstream model ignores. As two signed 13-bit halves that is `+136` low and `−120` high. A constant chroma offset of that kind would give a warm brown tint, so it may be Sepia's tint. **INFERRED, from values alone.** No measurement tests it.

This fits two earlier facts: emulated Sepia renders gray, identical to Monochrome (0 differing values, `X100T_STOCK_FILM_SOURCES.md`), and Jake's notes put Sepia's tint outside the recipe tables. Modeling it would mean guessing the hardware law. **BLOCKED until X100T or X70 camera evidence exists.** The emulator is unchanged.

## Not determined

- Whether Advanced Filters (Partial Color and others) use the bank on X100T as on X70. Not run.
- What the other `FFF445xx` fields (`0x504`–`0x540`, `0x560`–`0x578`) do. They do vary with ISO (`0x504`–`0x520`).
- The routine that fills the descriptor's source buffer.
- Any hardware semantics. Everything here is register traffic under emulation.
