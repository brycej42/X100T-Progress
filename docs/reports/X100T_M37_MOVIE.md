# X100T milestone 37: the two movie refusals (Gate 4)

*X100T research and development by Bryce Joles. The model rules cited are FujiMod's (Jake Teton-Landis, GPL-2.0), pinned fork `8ecd0309`, read only. Upstream `ba7e34a812` (frogboy33b) is cited, not adopted.*

2026-11-20. **Movie recording: NOT-EXERCISED. No model rule was relaxed and no value was replaced.**

## Route 1: DRIVE → movie, then the shutter (M34/M35; reconfirmed in M35)

**First unsupported operation:** the warp START, rejected by `warp.rs`'s packed-422 rule because **0x30 = 0x00040004** and **0x48 = 0x03E003E0** are nonzero.

**How the firmware selects that setup** (static; `reports/m37-prov/warp_paths.txt`):

- There is **one entry**, `0x97ee64`. It copies its 0x50-byte argument to the RAM struct at 0xC9764C, calls the parameter builder `0x97ea1c` (into 0xC9769C), then calls the register writer `0x97ed84`.
- The builder checks alignment (trap loops), then **branches on the table pointer `[r4+0x48]`**:
  - **null:** defaults: Q12 1.0 for 0x40/0x44; **0x48 halfwords = 0**; 0x4C = (1, 1); 31 × 0x10000 for the table from 0x60. These are exactly the values the model accepts.
  - **non-null:** copies everything from the caller's table, including 0x48's halfwords and the 31 table words.
- Independently, `0x97ed50`–`0x97ed60` sets **param+0x20 (0x30's low field) = 4 if the table pointer is non-null, else 0**.

**The movie configuration**, from the recorded registers, differs from the defaults **only** in 0x30 = (4, 4) and 0x48 = (992, 992). Its copied 31-word table equals the default (all 0x10000).

**Callers of the entry:** section5 `0x117dad8` and `0x117db90` (in `0x117d54c`) and `0x1344af4` (in `0x1344844`); overlay4a `0x1cb55b8`; overlay4b `0x1cfbaa8` and `0x1d41368`. Which of them passes a non-null table in still versus movie capture was not traced further: the still path's warp passes the model in every recorded still run.

## Route 2: Fn1 (stock default MOVIE), stock only, no menu (`reports/m37-prov/movie-fn1/fn1_movie.json`)

- **First unsupported operation:** the **image scaler** START (offset 4) written with **1** (mode 1) by `0x9398a4`. The model refuses: "scaler zero-chroma validity tags are unsupported".
- **Source raster** (decoded with the model's own fields): 720 × 408 at 0x74C3480, pitch 1,440. **All 146,880 packed-422 pairs have a zero Cb or Cr byte** (read after the refusal; the buffer could have changed).
- **No warp register was written** before the refusal: 23 writes, all to the scaler.

## Relation between the two

**They are independent.** Different blocks (warp vs. scaler), different routes, and different kinds of rule: a register-content rule in the warp against a pixel-content rule in the scaler. Route 2 stops before any warp write, so it says nothing about the warp. Route 1's watch covered only the warp, so whether its scaler would also refuse is **not known**.

## Hypotheses (unverified)

- The all-zero-chroma source in route 2 looks like an unfilled buffer at the moment the movie scaler first runs. The model's comment calls zero chroma "validity tags" in its retouch mode.
- Route 1's values could encode a distortion-correction parameter (upstream's reading for the X30). The X100T's flat table would make that remap an identity.

## Status

NOT-EXERCISED. Two exact blockers:

1. a warp model that defines nonzero 0x30/0x48;
2. a scaler mode-1 model that handles zero-chroma sources.

Neither is ours to change in the protected FujiMod copy.
