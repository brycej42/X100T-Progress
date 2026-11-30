# X100T tone curves and noise reduction

*Tone Curve and noise-reduction work by Taylor Chapman (heytchap) and Jake. X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation. Registers were found by comparing X100T's own stock settings (`reports/nr`), not copied from X70.

## Tone

Stock HIGHLIGHT TONE and SHADOW TONE are a hardware curve in the still bank.

| Control | Registers |
|---|---|
| HIGHLIGHT TONE | `FFF44120`–`FFF44130` |
| SHADOW TONE | `FFF44108`–`FFF4411C` |

Each word holds two 16-bit curve values. Highlight +2 also moves `FFF44108`.

**Override works.** A stub after stock's register copier (`0x97dff4`) writes chosen words.

| Test | Result |
|---|---|
| Stock's H+1 words on a stock H 0 camera | **Pixel-identical** to stock's own H+1 JPEG |
| No words | Pixel-identical to stock |
| New H+0.5, halfway between stock words | Bright-area mean 186.07 → 188.76 → 191.20 for 0, +0.5, +1 |

So half steps and custom curves can use stock's hardware, with no JPEG-seam cost. **Ready for integration:** half-step Highlight and Shadow, using stock words and interpolation.

Branches reviewed:

| Branch | State | Use |
|---|---|---|
| `tone-curve` on a private branch | A menu over stock H and S | Closest to X100T: one screen, stock values |
| a private branch | "design only, no code yet" | The half-step idea tested here |
| a private branch | Route notes for RGB curves | Not needed for this |

Open items: interpolation is a straight average, and was checked only at H+0.5. Words were read at one film, PROVIA. They depend on film and on the other tone control, so a real version must derive them from stock's values rather than store them. The override writes after each register copy, and has not been tried with bracketing or the film adapter. Editable control points, previews and the Film Editor are not started.

## Noise reduction

| Setting | `FFF44010` | `FFF44014` | Other |
|---|---|---|---|
| NR −2 | `0x000000` | `0x180000` | |
| NR 0 | `0x960096` | `0x180096` | |
| NR +2 | `0xfd00fd` | `0x1800fd` | `FFF44300` `0x101` from `0x10101` |

Luma texture words `FFF4401C`–`FFF44028` move with ISO: `0x29001D` at ISO 200, `0x2F003B` at ISO 500 and 640. `FFF44004`–`FFF4400C` and `FFF4471C` also move. X70's other NR words exist at the same addresses and hold values, but those did not move with the NR setting at ISO 200.

**Blocker: the emulator does not model NR pixels.** JPEGs at −2, 0 and +2 are pixel-identical (0 differing values). So no NR effect can be measured here, and removing a stage cannot be validated. No RAW reference exists either.

**Not ready for integration.** Stock's −2 already sets the strength field to 0. Anything beyond that would change stages whose X100T meaning is unproved, without any way to see the result. Nothing was disabled. Next step: read words at ISO 3200 and above, which needs correct ISO navigation; the menu keys tried reached only 500 and 640.

## Tone by film

`reports/tone/films.json`, at H 0 and S 0.

| Films | `FFF44108`–`FFF44130` |
|---|---|
| PROVIA, MONOCHROME, and the added films ETERNA, CLASSIC Neg., ACROS | One shared curve |
| ASTIA, Velvia, PRO Neg. Std | Flat: every word `0x2000200` |

So these words are not one fixed curve. Added films keep PROVIA's words here because their tone is set elsewhere by the adapter. Half steps therefore must be computed from stock's own adjacent steps for the current film, not stored. That was checked only for PROVIA. No native tone row is exposed yet.

## Native menus and persistence

GRAIN, HALATION and COLOR CHROME rows now exist; see `X100T_NATIVE_SETTINGS.md`. Tone and NR have no row. NR stays research: no Off control is exposed, because its image effect cannot be validated here.
