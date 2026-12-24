# X100T M86 — Which photo is being developed (B-27)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Until now, an effects pass read the film from the camera's live setting. In a film bracket, or after a quick film change, that
can be another photo's film. M86 finds stock's own name for a photo and uses it.

## 1. What stock does

* Each photo has a **capture stage**: a record of 0x33c4 bytes holding everything it was taken with.
* A burst of three uses three stages: 0x1fc0ca60, 0x1fc0fd04 and 0x1fc12fa8, for frames 1, 2 and 3. A single photo always uses the first.
* The film is at +0x50c, the drive mode at +0x4a8 and the frame number at +0x16bc.
* Stock writes a photo's MakerNote (0x11c4f90) with that stage **immediately before every synchronized main encode of the same photo**, for
  the preview inside a RAF as well as for the JPEG.

**Why there are three entries.** Stock clones the first stage twice, one per frame, and starts the next development before the current photo
is encoded. In film, ISO and white-balance brackets, one of the three photos is encoded after the next has begun, so "the latest development" is the wrong
answer. The MakerNote order is not affected by that overlap.

## 2. Evidence for the order

Passive runs on the approved emulator (`reports/m86_tools/b27_stage.py`, `reports/m86-prov/b27/stage.json`):

| Workflow | Photos | Each photo names its own development | Photos encoded after the next had begun |
|---|---:|---|---:|
| FINE+RAW, one photo | 1 | yes | 0 |
| CONTINUOUS, a held burst and one more press | 2 | yes | 0 |
| FILM SIMULATION BKT | 3 | yes | 1 |
| AE BKT | 3 | yes | 0 |
| ISO BKT | 3 | yes | 1 |
| WHITE BALANCE BKT | 3 | yes | 1 |
| DYNAMIC RANGE BKT | 3 | yes | 0 |
| Film bracket with two identical films | 3 | yes | 1 |
| Three photos, film changed between them | 3 | yes | 0 |
| The same with FINE+RAW | 3 | yes | 0 |
| Two film brackets in a row | 6 | yes | 2 |
| Bracket, then a single shot | 4 | yes | 1 |

## 3. What the mod now does

`X100T_PHOTO_RECORD` (on in the proposed default, 352 bytes; `=0` restores the old reading):

1. Stock's MakerNote call files the photo's stage and film.
2. The next synchronized main encode claims that record for its own request.
3. Only that request's pass can read it.
4. **If no record is found, the pass has no film.** It never borrows the live setting or another photo's. Film-dependent effects stay off,
   and a counter reports it.

The idea is upstream's (a private upstream change, Chris Rudmin). The X100T version is its own code and simpler, because this camera writes the MakerNote
immediately before each encode.

## 4. Proof

FILM BORDERS was on, because it prints the film's name into the picture. A wrong film would show at once.

| Bracket or series | Compared with | Pixels that differ |
|---|---|---:|
| Film bracket, frame 1 (PROVIA) | a single PROVIA photo | **0** |
| Film bracket, frame 2 (Velvia) | a single Velvia photo | **0** |
| Film bracket, frame 3 (ASTIA) | a single ASTIA photo | **0** |
| FINE+RAW, three photos with the film changed between them | the same three photos in FINE | **0, 0, 0** |
| Bracket of three PROVIA frames, frame 1 | a single PROVIA photo | **0** |

**Without the fix the fault is real and visible.** The same bracket with `X100T_PHOTO_RECORD=0` prints PROVIA on all three borders: frame 2 differs from
its reference in 38,839 pixels and frame 3 in 175,725, all in the border strip that names the film. The picture's own colors were right,
because stock develops them (`reports/m86-prov/b27/borders-before-after.png`).

A fair reference must be the same photo number in its run, because the border's grain changes with every photo. Frames 2 and 3 of the
three-PROVIA bracket have no such reference. They carry the right film, and differ from photo 1 by as much as two ordinary single photos of
one film do (7.0 million pixels, mean 0.8 of 255).

## 5. Limits

* RAW CONVERSION uses its own developed film (M66) and is not affected.
* The stage addresses are measured on firmware 1.11 only.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
