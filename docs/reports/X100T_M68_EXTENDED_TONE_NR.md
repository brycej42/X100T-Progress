# X100T M68 — HIGHLIGHT TONE, SHADOW TONE and NOISE REDUCTION: where they are consumed

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track D of M68. Static reading of the X100T 1.11 corpus (`.tools/corpus/x100t-111`) and experimental
emulator runs of stock (stage A): `qual68e/m68-t-tonewatch` (a read/write watch over the fields during a whole shot)
and `qual68e/m68-k-{hl,sh,nr}-*` (each set through stock's menu, then one manual 1/125 f/8 shot). No camera.

## Stock fields and enums

| setting | field (ui_input 0xca2704 +) | enum | setter |
|---|---|---|---|
| HIGHLIGHT TONE | 0xca2d34 (+0x630) | HARD 0 (+2), MEDIUM_HARD 1, STANDARD 2, MEDIUM_SOFT 3, SOFT 4 (−2); NUM 5 | 0x903a4c, via 0x90d93c (profile getter 0x8a092c(0x1a6), map 0x8a1600) |
| SHADOW TONE | 0xca2d38 (+0x634) | same shape | 0x903abc, via 0x90d9a8 |
| NOISE REDUCTION | 0xca2b90 (+0x48c) | SOFT, SLIGHT_SOFT, STD, SLIGHT_HARD, HARD | 0x900f08; menu key 0x1f, Q id 0x16e |

`0x152f3xx` is a save/restore cache in dispatcher 0x107df0c, written back through setter 0x8a090c for settings 0x16e
(NR), 0x1a6 (HL) and 0x1a7 (SH). It is not an imaging consumer.

## Who reads them during a shot

The watch covered 0xca2b90–94, 0xca2d30–40 and 0x152f3f0–428 from before the shot until after it (instructions
190 M–894 M; the shot is 190 M–794 M). It recorded 25 accesses, all reads:

| address | reader PC | function | count |
|---|---|---|---|
| 0xca2d38 (SHADOW) | 0x9111e8 | 0x910f84 (UI) | 12 |
| 0xca2d30 (+0x62c) | 0x911218 | 0x910f84 (UI) | 12 |
| 0xca2d30 | 0x10553a8 | 0x1054f98 (UI event dispatcher) | 1 |

The last access is at 237 M. **No code read HIGHLIGHT TONE, NOISE REDUCTION, ND or the 0x152f3xx cache while the
shot was processed.** The imaging path therefore consumes values the setters had already converted and handed on.
This matches the static finding that only the setters, UI 0x910f84 and lookup 0x108bc04 read the fields.

## Settings through stock's menu (SHOOTING MENU 2 rows 3-5)

| run | field after | mean luma | luma std |
|---|---|---|---|
| reference | HL 2, SH 2, NR 2 | 225.4 | 5.43 |
| HL up 2 | HL **0** (+2, HARD) | **236.9** | 3.70 |
| HL down 2 | HL **4** (−2, SOFT) | **209.5** | 7.14 |
| SH up 2 | SH **0** (+2) | 225.4 (equal) | 5.43 |
| NR down 2 | NR **0** | 225.4 (pixel-equal) | 5.43 |
| NR up 2 | NR **4** | 225.4 (pixel-equal) | 5.43 |

HIGHLIGHT TONE reaches the pixels of the near-white field, in the expected direction. SHADOW TONE has no shadows to act
on here. NOISE REDUCTION left the JPEG pixel-equal: the build 4 field carries shading but apparently no noise for NR
to act on (not established).

## Extended tone and NR

Stock's enums hold five values (±2 in whole steps). Values outside them (FujiMod's extended or half-step tone) would
have to enter where the setters convert the enum for imaging (0x8a1600 and the setter bodies), not at the fields: no
consumer reads the fields during a shot. That conversion's output format was not traced. **No extended tone or NR was
implemented in M68. Dependency:** the converted parameter's destination and format, traced with a write watch from
setter 0x903a4c onward. FujiMod PR a private upstream change is not used as a tone reference. SMOOTH SKIN and GRAIN TEXTURE keep their
classifications.

NO CAMERA EXECUTION.
