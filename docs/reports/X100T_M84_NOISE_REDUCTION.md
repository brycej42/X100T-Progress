# X100T M84 — Noise reduction (B-02)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Extended noise reduction was not implemented. B-02 stays BLOCKED.** No unrelated JPEG smoothing was
substituted.

## 1. Stock NR at −2, 0, +2

Runs m84-probe-nr-m2, -0 and -p2 used the M83 probe flags without its watches, with the emulator sensor scene:

| NR | Stored +0x48C | Maker note 0x100e | Decoded pixels |
|---|---|---|---|
| −2 | 0 | 0x0200 | identical |
| 0 | 2 | 0x0000 | identical |
| +2 | 4 | 0x0100 | identical |

Stock records each level correctly; the stored value is the level + 2. All three JPEGs decode to the same pixels: the
emulator does not apply the hardware NR stage. A level outside ±2 could not be told apart from these in emulation, and
no stock coefficient source beyond ±2 was found. The first attempt used the host plane by mistake; it is preserved as
`attempts/nr-host-plane-1`.

## 2. Remaining condition

1. A stock source of NR coefficients beyond ±2.
2. An emulator model of the NR stage. Without one, a change in output cannot be verified, so the photographic question
   stays unanswered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
