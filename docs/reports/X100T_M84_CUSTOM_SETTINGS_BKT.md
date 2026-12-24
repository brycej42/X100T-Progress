# X100T M84 — CUSTOM SETTINGS BKT

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Not implemented. DEFERRED.** Stock bracketing was traced passively. The X100T does develop several
images from one acquisition, but the per-development seam a custom-settings bracket needs is not established. One
sensor acquisition cannot give three different exposures, and none is promised.

## 1. Acquisitions per press

Experimental runner build 4, M74's bracket setup (manual focus, 1/500 s, f/8). Jobs `m60/qual80/m84-bkt-*`, written by
`bkt_trace.py`. Acquisitions were counted from the bus observation of the image input window 0xfff10000
(peripheral_19_image_input), at 15 transactions per acquisition. Developments were counted from the files.

| Drive mode | Image-input transactions | Acquisitions | JPEGs |
|---|---|---|---|
| STILL IMAGE (stock) | 15 | 1 | 1 |
| FILM SIMULATION BKT (stock) | 15 | 1 | 3 |
| ISO BKT (stock) | 15 | 1 | 3 |
| WB BKT (stock) | 15 | 1 | 3 |
| AE BKT (stock) | 45 | 3 | 3 |
| DYNAMIC RANGE BKT (stock) | 45 | 3 | 3 |
| STILL IMAGE, mod (plan B) | 15 | 1 | 1 |
| FILM SIMULATION BKT, mod (plan B) | 15 | 1 | 3 |

FILM SIMULATION, ISO and WB bracketing are development brackets: three developments of one RAW. AE and DR are
exposure brackets: three acquisitions.

## 2. Run identity

The DRIVE root is 0x77 → 0xa9f944, and the per-press counter is at +0x16BC (verified in M83, re-read in M84). A press
increments the counter once, so it identifies the press, not each of its three developments. Upstream a private upstream change keys custom
frames by still run on the X70; that key was not ported. Its X100T equivalent, the development index inside a
FILM SIM BKT press, is not identified.

## 3. Remaining acceptance condition

1. Find, read only, the X100T value that selects the film for development 1/2/3 of a FILM SIMULATION BKT press.
2. Show that a full settings snapshot (film, tone, color, WB shift, NR, grain, Chrome and effects) can be applied at
   that index and restored after the press.
3. Then check the edge cases:
   * three distinct valid files;
   * each equal to an independently configured single shot;
   * original settings restored;
   * cancellation, card full and power-off mid-bracket.

None of these were exercised; the questions about outputs and restoration have no answer yet.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
