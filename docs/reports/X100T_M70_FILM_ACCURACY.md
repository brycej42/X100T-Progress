# X100T M70 — film simulations: revalidation on held-out sensor-side scenes

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track D. Experimental emulator. Data: `reports/m70-prov/measure/film.json`; runs `qual70f`.

**Result: every M52 claim checked here holds on scenes M52 never used. No table was changed.** There is no reference photograph, and colorimetry in the scene model is relative only (X100T_M70_SENSOR_SCENE_VALIDATION.md §3).

## 1. Runs

* **Setup.** Stage G (the M67 plan, image `e9a1f9b4…2dcc9`), 1/500 f/8, ISO 200.
* **Film selection.** Each film is chosen in SHOOTING MENU 1 > FILM SIMULATION (FINE+RAW path of M65) and read back at 0xca278c.
* **Scenes.** m70-tone and m70-nature (held out: M52 used `film_scene`).
* **Control.** A stage-A stock PROVIA run on m70-tone. 25 runs; every film field read back as requested.

## 2. Measurements (m70-tone: wedge G at steps 0, 2, …, 20; mean C\* of the eight color patches; neutral C\*)

| Film | Value | Wedge | C\* (8) | Neutral C\* | Nature gray card L\*a\*b\* | Skin disc L\*a\*b\* |
|---|---|---|---|---|---|---|
| PROVIA | 0 | 0 0 2 10 26 47 69 88 103 117 129 | 56.8 | 0.0 0.9 1.1 | 12.1 −0.2 1.2 | 33.4 26.3 34.4 |
| Velvia | 3 | 0 0 1 5 20 41 66 87 104 118 129 | 65.4 | 0.2 0.7 0.8 | 9.1 0.0 1.0 | 35.4 35.6 46.8 |
| ASTIA | 1 | 0 0 2 11 26 46 69 88 105 120 132 | 61.0 | 0.0 0.8 0.8 | 12.1 −0.1 0.9 | 33.7 27.9 38.2 |
| CLASSIC CHROME | 13 | 0 0 2 9 24 43 64 83 101 117 131 | 46.1 | 0.0 0.7 1.3 | 10.7 −0.4 1.1 | 32.1 24.8 25.8 |
| PRO Neg. Hi | 12 | 0 0 3 8 23 42 64 85 103 117 129 | 53.1 | 0.0 0.5 1.0 | 10.0 0.1 0.8 | 32.1 26.2 32.8 |
| PRO Neg. Std | 11 | 0 2 8 20 35 53 71 88 104 117 129 | 50.9 | 0.2 0.9 1.0 | 16.0 −0.1 0.8 | 33.4 20.1 23.3 |
| ETERNA | 14 | 4 4 7 15 36 57 74 90 105 118 129 | 49.0 | 0.2 1.0 1.0 | 17.4 −0.4 1.2 | 33.4 17.3 27.3 |
| Classic Negative | 15 | 0 0 2 11 26 43 61 80 99 118 135 | 41.0 | 0.0 0.9 1.1 | 11.7 −0.1 0.1 | 30.4 22.3 28.8 |
| Bleach Bypass | 16 | 0 0 3 11 28 43 60 81 101 118 134 | 30.5 | 0.0 0.8 1.1 | 12.2 0.0 0.0 | 28.7 13.5 11.5 |
| Nostalgic Neg. | 17 | 0 0 1 4 23 52 72 90 104 117 128 | 61.6 | 0.0 1.7 1.6 | 12.7 2.1 3.2 | 34.6 28.6 45.4 |
| REALA ACE | 18 | 0 0 2 10 26 46 69 88 103 117 129 | 56.8 | 0.0 0.9 1.0 | 12.1 −0.5 1.2 | 33.7 24.0 34.3 |
| ACROS | 20 | 0 0 2 8 23 41 65 85 101 115 126 | 0.0 | 0.0 0.0 0.0 | 10.4 0.0 0.0 | 30.6 0.0 0.0 |

## 3. Checks

| M52 claim | Held-out result |
|---|---|
| Stock films pixel-identical with the mod loaded | **holds**: stage-G PROVIA vs stage-A PROVIA, max pixel difference 0 |
| REALA ACE's tone is X100T PROVIA's curve exactly; only color differs | **holds**: wedge identical; image mean abs difference 0.61, max 18 (color stages) |
| ACROS zero chroma | **holds**: C\* 0.0 everywhere |
| Each added film writes its own processing | **holds**: 12 distinct JPEGs |
| Stock saturation order (Velvia > ASTIA > PROVIA > Pro Neg Hi > Pro Neg Std > Classic Chrome) | **holds** |

Characteristics of the added films are consistent with their intent:
* ETERNA: lifted blacks (4), low chroma.
* Bleach Bypass: lowest chroma of the color films.
* Classic Negative: low chroma, hard top.
* Nostalgic Neg.: warm gray card (a\* 2.1, b\* 3.2).

These are qualitative observations, not accuracy.

## 4. Decision

No M52 table changed. A change needs a demonstrated improvement against a suitable reference, and none exists here: the scene model's color is not colorimetric.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
