# X100T M56: image quality, memory and cost

*X100T research and development by Bryce Joles.*

2026-12-02. Evidence level: emulator JPEGs, fixed seed, X-E2 sensor data; no X100T color claim. Machine-readable: `reports/m56-prov/m56.json`.

## Output

- **OFF:** BORDERS OFF is pixel-identical to M55's effects-off chart. With BORDERS OFF, STYLE has no effect.
- **Coverage:**
  - every style at L 3:2, L 16:9 and S 1:1, and 35MM NEGATIVE at all nine sizes;
  - camera-side scene with PROVIA, ETERNA, ACROS, card film 200 (every effect + LIGHT LEAKS + 35MM NEGATIVE), and ETERNA with every effect + leaks + 35-TO-120.
  - Sheets: `sheet-borders.png`, `sheet-combined.png`.
- **RAW:**
  - RAW+JPEG L 3:2 with a frame: the RAF's CFA is identical to the unframed shot;
  - S 1:1 35-TO-120: CFA unchanged, JPEG 1664×1664;
  - the RAF preview is not re-encoded by the pass.
- **Geometry:** `X100T_M56_FILM_BORDERS.md`.

## Memory

| Item | Bytes |
|---|---:|
| Mod image | 313,604 → **320,424** (+6,820: engine 5×7 font and drawing, settings, menu, recipes, reset and C1–C7 through the shared tables) |
| Headroom | 7,256 |
| STATE | page table and recipe array grown in place; high-water `+0x2c00` unchanged |
| Scratch lease | 503,168 (unchanged; the frame uses none) |
| Spill | off |

## Cost (still pass, board instructions; not camera time)

| Configuration | Pass |
|---|---:|
| Effects off | 0.5 M |
| 35MM NEGATIVE, 35MM SLIDE | 17 M |
| INSTANT | 8 M |
| THIN BLACK | 2 M |
| 35-TO-120 | 9 M |
| ETERNA, every effect + leaks | 1,770 M |
| ... + 35-TO-120 | 1,780 M |

**Notes:**
- Only border pixels are written, and OFF returns before reading the plane.
- LIGHT LEAKS' M55 costs are unchanged.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
