# X100T film simulation port

*FujiMod by Jake. X100T research and development by Bryce Joles.*

## Stock reference: complete for parameters

X100T's 11 films, as stored by stock code when selected in picker order:

| Picker | fsim | Film | Film index | Words vs model |
|---:|---:|---|---:|---|
| 0 | 0 | PROVIA/Standard | 0 | 30/30 |
| 1 | 3 | Velvia/Vivid | 4 | 30/30 |
| 2 | 1 | ASTIA/Soft | 5 | 30/30 |
| 3 | 13 | Classic Chrome | 8 | 30/30 |
| 4 | 12 | PRO Neg. Hi | 7 | 30/30 |
| 5 | 11 | PRO Neg. Std | 6 | 30/30 |
| 6 | 7 | Monochrome | 2 | Matrix row |
| 7 | 9 | Monochrome + Ye | 2 | Matrix row |
| 8 | 8 | Monochrome + R | 2 | Matrix row |
| 9 | 10 | Monochrome + G | 2 | Matrix row |
| 10 | 5 | Sepia | 3 | 30/30 |

Status: **Verified** against strict stock execution in the emulator, using stock default cfgdata.
**Not** verified against a physical X100T or real photographs.

Stock words for every film are in `reports/rec-sweep-1/rec-sweep.json`, recorded in true UI 3 / system 1 with a
stock-formatted card. Every selection's upload equals the shadow. `reports/film-sweep-1/` is the older setup-state run.

### Stock JPEGs

All 11 stock films give distinct JPEGs with no host rendering: `reports/film-capture-all/`, on a dimmed scene.

On the red patch the filters behave as expected: Mono+R 34, Mono+Ye 23, Mono 21, Mono+G 13.

**Known gap, Sepia:** the saved JPEG is gray, with the same patch values as Monochrome. Stock uploads the tint words (`0x628=0x200`, `0x62C=0x1F880088`, `0x63C=0x100010`), matching Jake's X70 constants, but the still model doesn't apply them. Their channel order is unmeasured, so it wasn't guessed.

### Live rendering

`film_live.py` renders the scene from bus-observed bank words and feeds it to live input. PROVIA and Velvia then
differ visibly: `reports/film-live-1/`. The model is fitted to X70, so this demonstrates the data path, not X100T color.
Without it the video plane is byte-identical across films, because the scene enters after the ISP stage.

### Selecting Velvia changes

Stock execution changes 38 words from PROVIA. The model predicts 27 of them, and predicts none that stock leaves unchanged. The other 11 are the gain table.

## Word layout

| Group | Offsets | Model |
|---|---|---|
| Gain table | `0x304–0x32C` | Uploaded by stock; offline formula Unknown |
| Color matrix | `0x400–0x414` | Yes |
| Tone curve | `0x500–0x53C` | Yes, type 0 / DR slot 1 |
| Chroma | `0x604–0x608` | Yes, `floor(m × scale / 128)` |
| Luma bands | `0x640–0x654` | Yes |

Scale is 128 in X100T's executed state. Jake's X70 recording uses 141; its setting source is Unknown.

## Added films

| Film | Data available here | Profile class | X100T status |
|---|---|---|---|
| Classic Negative | Matrix, chroma, curve | Camera-calibrated **on X70** | Host model only; unverified on X100T |
| ETERNA | Recovered recipe | Approximate on X70 | Host model; unverified on X100T |
| Bleach Bypass | Recovered recipe | Approximate on X70 | Host model; unverified on X100T |
| Nostalgic Neg. | Recovered recipe | Approximate on X70 | Host model; unverified on X100T |
| REALA ACE | Recovered recipe | Approximate on X70 | Host model; unverified on X100T |
| Neutral | Derived in `generate.py` | Unverified | Not started |

Recovered locally with Jake's extractor and `fit()`. See `X100VI_FILM_REFERENCE.md`, including the direct versus relative matrix question.
Its `scope` note says they omit modern extended color and REALA selective color.

X70-calibrated values transfer as numbers, but their appearance on X100T is **Unknown**: same word layout, unproven sensor and pipeline equivalence.

## Why adaptation looks feasible (Inferred)

- The descriptor table, tone curves and the copy function are byte-identical.
- X100T accepts the same word layout, and the same film recipes are present in stock defaults.
- `film_recipe` writes only groups stock X100T also writes.

## Separate capabilities

| Capability | Assessment |
|---|---|
| ACROS (4 variants) | Tone prototypes run in emulation; grain is separate. See `X100T_ACROS_RESEARCH.md` |
| Grain | Likely a new stage; no stock path found |
| Color Chrome | Likely a new stage; no stock path found |

No X100VI film is claimed as exact. Full 20-film parity remains a research goal.

## Next

1. Choose direct or relative matrices using reference images.
2. Move to firmware only after the mod load path is correct.
