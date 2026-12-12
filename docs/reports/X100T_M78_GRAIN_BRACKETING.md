# X100T M78 — grain in FILM SIMULATION BKT (Track D, §24-§25; issue a private upstream change)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Desk analysis; no change to the mod.

**What M78 settles:** M74 (X100T_M74_GRAIN_BRACKETING.md) left a grain *bracket* unbuilt because its semantics were undefined. Upstream has since defined grain *within* FILM SIMULATION BKT, which is a different thing: each frame's grain follows its own film. Upstream defines no bracket that varies grain, so M74's conclusion stands for that.

## 1. Upstream's semantics (read from source, not guessed)

Issue a private upstream change is the X100T walkthrough-failures tracker: "remaining walkthrough failures after a private upstream change". Grain bracketing is one item in it.

From `film-grain/README.md` and `film-grain/walkthroughs/bracketing.py` at `<private rev>`:

* "each JPEG still records its own film's grain". `lib/films` latches each still development's film, ISO class and NR, and hands each encode its own frame's values. FILM SIMULATION BKT develops two frames before encoding the first.
* Under STRENGTH AUTO, the walkthrough expects MakerNote GrainEffectRoughness 0 for ACROS (its own grain) and 32 (WEAK) for PROVIA and Velvia at the emulator's ISO 200.
* ACROS has its own grain term (X100VI: 2, 4, 5 and 8 by ISO, plus 2, 1 or 0 at NR −2, −1 and 0). With LARGE, that term adds in variance.

## 2. Ours

* GRAIN EFFECT has OFF, WEAK and STRONG; there is no AUTO and no ACROS term. Every frame of a bracket gets the live strength and size. That matches upstream for fixed strengths, except for ACROS's extra term.
* The film our passes read is the developed film for a RAW CONVERSION and the shooting film for a shot (`mod/x100t_still_effects.c`, `pass_film`).
* **Observation (not verified):** HALATION's monochrome fallback (WARM to NEUTRAL) reads the film at `0xca2704 + 0x88` (line ~271). M74 found that the still pass receives each bracket frame's film, but did not show which word carries it. If `0xca2704 + 0x88` is the menu's film rather than the frame's, a bracket mixing color and monochrome films could give a frame the other frame's fallback. No bracket-with-halation run exists to confirm or refute this.

## 3. Decision

* No change in M78.
* AUTO and ACROS's term are new behavior, not a fix, and need their own feature work.
* The halation observation needs a FILM SIMULATION BKT run with HALATION WARM and ACROS + PROVIA before any change. It is listed as a next-milestone item.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
