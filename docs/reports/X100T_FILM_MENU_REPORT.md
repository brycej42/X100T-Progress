# X100T processing completion and native film menu

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-04. Emulator only. Stock X100T 1.11 code on the strict board, with the adapter and menu tables placed in emulated RAM at REC. Still images use borrowed X-E2 sensor and still models, so JPEGs show parameters taking effect, not X100T color.

## Results

| Goal | Result |
|---|---|
| gain_b understood | **Yes.** Film is deliberately absent; recipe branch implemented and harness-tested |
| Neutral explained | **Yes.** Darkness comes from its parameters; no defect found, nothing changed |
| ETERNA selected with normal controls | **Yes.** `fsim` 14 by key presses, no substitution |
| Verified ISP parameters | **Yes.** All predicted words match the shadow and the upload |
| Five other films in the picker | **Yes.** All selected and photographed natively |
| Stock films preserved | **Yes.** 11 of 11 identical with adapter and menu installed |

## Phase 1: gain_b

Evidence: frame-chain trace (`reports/film-processing/trace`), X100T bytes and Jake's decomp.

- **Who calls it.** `scan_serialize_configuration48` picks the site from the export mode byte. Mode 2 or 4 with `+0xec == 0` reaches `+0x14c`. Modes are set by `+0x144` and related fields (`configuration_export_mode_byte`).
- **Why no film.** In observed runs it fires only on a temporary `scan_options` on the stack (`0xd9bf64`). Stock routine `0x1208ed8` builds it, called from `0x11f57c4`, whose only caller is `0x11ff12c`. That builder stores a literal 0 in the film field (`mov r3, #0` at `0x11f57fc`, stored at `0x11f5804`). Both routines match X70 word for word after normalization.
- **Conclusion.** The film is intentionally absent. It is not inherited or captured earlier, and it should not be forced.
- **Where the output goes.** The builder serializes into `0x15ef1ac`, the live context's serialized block (`0x15eef44 + 0x268`). The live bank briefly receives film-0 words during capture, then the selected film returns. The still bank is unaffected. Inferred: a fixed reference state around capture. Its purpose is unknown.
- **Photos do not depend on it.** The still context `0x1575c7c` carries the film and uses gain_a.
- **Recipe branch.** Unchanged, and now exercised in the harness through the real stock serializer with `+0x144 == 5`: the hook fires at `+0x14c` and the recipe applies. No observed firmware run reaches this branch with a film selected.

## Phase 1: Neutral

| Check | Result |
|---|---|
| Still bank, Neutral vs PROVIA | Exactly 38 words differ: 11 gain, 6 matrix, 14 curve, 2 chroma, 5 luma band |
| Gain source in capture | Unity reached the still bank through gain_a |
| Curve at input 512 of 4095 | PROVIA 97, Neutral 32 (8-bit output) |
| Prediction | Scene fitted from the PROVIA JPEG, developed with Neutral's words: mean error 0.6 of 255 across 12 patches |

**Cause:** the parameters. Neutral is a straight-line curve with no gamma lift, plus unity gain where PROVIA's table runs from 1.0 to about 1.75 times, on a scene already dimmed to 0.3. Jake's README describes this identity design. No processing stage is missing and the emulator did not cause it, so no code changed.

Limits: the prediction uses Jake's model, which shares lineage with the emulator's still path. Jake's notes report that model bit-exact on 5,582 patches from X70 camera sessions with neutral words, but that is X70 evidence. No X70 emulator run of Neutral was done. The X70 comparison is by recipe and recorded words only.

**New finding:** 28 of 30 PROVIA film words equal X70's recorded words. The two chroma words differ: X70 `0x592` against X100T `0x50f`, about 10% higher on X70. The same recipe therefore gives different chroma relative to stock on the two bodies. Recipes are passed unchanged. **Corrected 2026-11-05:** this was not a body difference. The X70 recording was captured at Color +2 (141/128); Color 0 values match. See `X100T_FILM_UI_REPORT.md`.

## Phase 2: X100T layout adapter

`src/x100t_dev/film_menu.py` is separate from Jake's X70 code and leaves the X70 ABI and its check unchanged. It builds tables from the running board's stock tables and checks every word before writing.

| Item | X70 | X100T | Located by |
|---|---|---|---|
| Node size | 36 | 44; children `+32`, records `+36` | Facts |
| Shooting menu film node | `0xa80174` | `0xa8d094` | Structure scan; unnamed in facts |
| Q node | `0xa95580` | `0xaa5698` | Structure scan; unnamed in facts |
| Fn / custom nodes | `0xa7b24c` / `0xa82bb4` | `0xa8675c` / `0xa904ec` | Facts |
| Bracket nodes | 3 | `0xa9d62c`, `0xa9e054`, `0xaa27f4` | Facts, settings `0x195`–`0x197` |
| Availability | 4 tables, 24-word rows | `0xab5684`, `0xab2eb8`, `0xab308c`, `0xab3260`, 9-word rows | Film column plus setting IDs |
| Compatibility | 13 columns, 2 rows | 12 columns, 1 row; caller `0x8a1dd4` | Bytes and call arguments |
| Sentinel | `0x108a1b0` and 2 calls | `0x1088268`, `0x1087100`, `0x1088488` | Instruction and setting |
| Text limit | `0xde6` | `0xd1d`; 30 bounds, 6 pointers | Jake's catalog hooks; bytes checked |

The 13 data symbols missing earlier were resolved or shown to be different on X100T, without adding invented symbols. Located addresses stay in the X100T module. `ui_special_record_mode_setting_count` was not located, so the count for special modes `0x1d`/`0x1f` stays at 11 and added films may be unavailable there.

### Selection path

Key press → stock picker → conversion table → setter `0x9031fc` → `0xca278c = 14` → `scan_set_option_108` → adapter hook → recipe → stock serializers → shadow → bank upload. The adapter's test trigger stays unset.

### Tested results

| Test | Result |
|---|---|
| ETERNA, Classic Negative, Bleach Bypass, Nostalgic Neg., REALA ACE, Neutral in the shooting menu | All selected; names render; zero word and upload mismatches |
| Native photos vs test-selected photos | Decoded pixels identical for all six |
| MakerNote FilmMode | `0xf100`–`0xf105` |
| Reopening the picker after a photo | Film retained |
| Custom C1: edit, save, recall | Works; `fsim` 14 after recall; photo matches ETERNA |
| Film bracket picker | Added films listed; Film 2 stores 14 |
| Stock films with menu installed | Words, uploads and pixels identical |

### Unsupported or untested

| Path | Status |
|---|---|
| Persistence across power cycle | **Not testable yet.** A stock Velvia selection is lost the same way, because no clean shutdown runs. Unknown whether stock keeps or rejects 14 |
| Film bracket capture | **Blocked.** No photo is produced, and the same happens with no adapter |
| Playback | **Blocked.** `K_PLAY` hits the unmodeled bus 1 refusal at `0xfff85050`, with or without the adapter. Stock handling of the private FilmMode tag is unknown |
| RAW conversion | **Unsupported.** No RAF output in this emulator path; its film list is not located |
| Q menu change | **Untested.** Table patched and Q screen opens, but no dial binding exists in the key transport |
| Fn film selection | **Untested.** Table shared with the shooting menu |
| Boot-time install | **Not built.** Adapter and menu install at REC |

## Other limits

- Added films show PROVIA's icon. Text and captions show the name only; bitmaps and descriptions are not added.
- Picker order appends added films after Sepia.
- The Japanese UI comes from the retained NAND.
- `0xe100` text encoding comes from Jake's X70 notes and rendered correctly here.
- Clang is not GCC 4.6.4. Neither menu tables nor adapter have been compared with a reference build.
- NO SAFE REGION VERIFIED stands. Region `0x4d0000`–`0x600000` is only used in the emulator.
- Nothing here is camera-compatible: no firmware image, patched unit, loader or card file exists.

## Next emulator-only milestone

Model enough clean shutdown to retain settings, then test what stock does with a stored 14 with and without the adapter. That needs boot-time install, and it is the most important unknown for any future use.
