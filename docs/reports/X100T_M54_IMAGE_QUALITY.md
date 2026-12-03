# X100T M54: image quality (LIGHT LEAKS engine)

*X100T research and development by Bryce Joles. Grain, halation and Color Chrome are Taylor Chapman's engines (unchanged).*

2026-12-02. Evidence level: emulator captures with a fixed seed (the harness default), and host tests on a synthetic plane. X-E2 sensor data; no X100T color claim. Machine-readable: `reports/m54-prov/m54.json`. Sheet: `reports/m54-prov/sheet-leaks.png`.

## Results

| Setting (bounded chart, L 3:2) | Pixels changed | Mean ΔY | Mean ΔC | Max ΔY | Leaks |
|---|---:|---:|---:|---:|---:|
| OFF (word 0) | 0: **pixel-identical** to no word at all | — | — | — | — |
| SUBTLE WARM | 9.5 % | 2.45 | 0.37 | 102 | 2 |
| STRONG WARM | 33.2 % | 22.3 | 2.73 | 203 | 2 |
| STRONG RED | 33.2 % | 22.3 | 2.83 | 203 | 2 |
| STRONG RAINBOW | 33.2 % | 22.3 | 2.58 | 203 | 2 |
| EXPIRED only | 99.4 % | 8.8 | 1.02 | 23 | 0 |
| STRONG WARM + EXPIRED | 100 % | 27.8 | 6.47 | 204 | 2 |

**Same seed, same plan:** the three STRONG colors share one plan, so the same pixels change; they differ only in color, and the three images are distinct.

**Camera-side scene:**
- PROVIA, STRONG WARM: a colored leak.
- ACROS: leaks and EXPIRED leave chroma at 128 ± 1 (luminance only).
- ETERNA with every effect plus STRONG RAINBOW and EXPIRED: runs to the end and changes the image as expected.

**Host, exact** (`tests/test_m54_leaks.py`; AddressSanitizer and UBSan, 8 seeds × 6 settings):
- OFF changes nothing;
- leaks never lower Y;
- no byte outside the window or in row padding changes;
- STRONG draws at most 3 leaks, SUBTLE at most 2;
- some seeds draw none;
- every lit plan differs from the others;
- EXPIRED lifts the darkest input within its documented range;
- monochrome output differs from color.

**Decoded JPEGs** show Y up to 3–6 codes lower near strongly colored leaks. That is JPEG chroma subsampling and the RGB round trip, not the engine (`lowest_dy` in `m54.json`).

## Geometry, RAW and variation

- **L 16:9 and S 1:1:** written at 4896×2760 and 1664×1664, with leaks placed in the window the encoder keeps (request `+0xa0`/`+0xa4`).
- **RAW+JPEG L 3:2:** the RAF's CFA data is identical with leaks on and off (32,909,312 bytes). The RAF preview is not re-encoded by the pass.
- **Four consecutive shots** with STRONG: four different images (the per-shot plan).
- **Not run in M54:** all nine sizes with leaks (two non-3:2 windows and L 3:2 were), and RAW+JPEG S 1:1 with leaks.

## Cost

| Item | Value |
|---|---|
| Mod image | 313,060 bytes (+10,176: engine code and 6,912 bytes of tables); headroom 14,620 |
| Pass, OFF | +0 (returns before reading the plane; pass total 0.5 M board instructions) |
| Pass, STRONG (2 leaks) | 394 M board instructions (about clarity's 540 M) |
| Pass, EXPIRED only | 226 M |
| Pass, STRONG + EXPIRED | 627 M |
| Scratch lease | unchanged (503,168); the engine takes none |

**M52 and M53 behavior preserved:** stock and corrected films, recipes, duplicate and delete, and persistence are unchanged; the full regression replays them.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
