# X100T M55: image quality and cost (native LIGHT LEAKS)

*X100T research and development by Bryce Joles. Grain, halation and Color Chrome are Taylor Chapman's engines (unchanged).*

2026-12-02. Evidence level: emulator captures, fixed seed, X-E2 sensor data; no X100T color claim. Machine-readable: `reports/m55-prov/m55.json`. Sheet: `reports/m55-prov/sheet-leaks.png` (identical chart and camera-side scene across settings).

## Output

- **Native = M54:** native settings render pixel-identically to M54's validated engine at the same seed. The M54 image-quality measurements therefore hold for the native feature: changed area, ΔY and ΔC per setting, screen-blend brightening only, writes confined to the saved window, and monochrome luminance only (`X100T_M54_IMAGE_QUALITY.md`).
- **18 combinations:** with LEAKS OFF, COLOR has no effect (000 = 010 = 020; 001 = 011 = 021); the 12 lit combinations are each their own image.
- **OFF:** pixel-identical to M54's effects-off chart; FILM EFFECTS RESET returns to it.
- **Representative coverage:**
  - stock PROVIA, added ETERNA and ACROS on the camera-side scene;
  - ETERNA with every effect plus leaks;
  - all nine sizes;
  - RAW+JPEG L 3:2 and S 1:1 (RAF CFA unchanged; JPEG at its size);
  - recipe, C1 and restart equivalence.
- **Card films:** not run with leaks in M55. They go through the same pass, after film processing.
- **Previews:** RAF previews follow the M54 rule; the pass does not re-encode them.

## Cost (board instructions, emulated; not camera time)

| Configuration | Still pass |
|---|---:|
| Effects off | 0.5 M |
| STRONG WARM | 394 M |
| EXPIRED only | 225.5 M |
| STRONG RAINBOW + EXPIRED | 627 M |
| ETERNA, every other effect | 1,136.5 M |
| ETERNA, every effect + STRONG RAINBOW + EXPIRED | 1,770 M (+633.5 M) |

**Unchanged from M54:** native integration added no per-pixel work.

**Optimization review:**
- The lit loop does one 64-bit multiply, one table lookup and the screen arithmetic per pixel pair, plus a hash for dither.
- EXPIRED is three byte lookups per pair over the whole window.
- No change was made in M55: any rewrite would have to reproduce the validated pixels, and the cost is close to clarity's.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
