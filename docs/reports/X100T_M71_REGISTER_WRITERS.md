# X100T M71 — still-engine register writers

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Static: `reports/m71_tools/xrefs.py`, `reg_groups.py` (-> `reports/m71-prov/measure/reg-groups.json`,
3485b890…), `gain_grid.py`; disassembly by `reports/m70_tools/armdis.py`. Runtime: experimental build 4 with the
M71 bus transaction watch (`BW`/`BWE`, added to `experimental/m63_loader/run.py`; read only).

## Runs

| Run | What | Result |
|---|---|---|
| `qual71w/m71-w-shot-base` | bus watch FFF44000–FFF46100 and FFF19000–FFF1A000 around one shot | 1,897 transactions, 1,859 writes; 1,009 still-engine writes, **every one from pc 0x97e034 (CPU 0)**; 850 live-view bank writes; none omitted (bus00.json bd978d6f…) |
| `qual71w/m71-w-shot-hl+2` | same, HIGHLIGHT +2 | same counts; **6 of 1,008 still addresses differ: FFF44108, FFF44120–130** (89c853c1…) |
| `qual71w/m71-w-chg-hl+2` | bus watch around the menu change only, no shot | 170 writes, all to the live-view bank; **0 still-engine writes** |
| `qual71p/m71-p-hl+2`, `m71-p-nr+2` | RAM write watch on the gain and luma shadows from the change through the shot | shadow words written at shot time by the encoders (gain pcs 0x93da74/0x93da94; luma pcs 0x93dcc8–0x93defc) |
| `qual71t/m71-t-hl+1`, `-velvia-hl+1`, `-acros-sh-1` | read watch on 0xb60000–0xb68000 around the shot | the grid is read only by pc 0x93b514 (510 reads each, stride 0x30 at +0x2c, i.e. the key words); the watch hit its 65,536-record bound on another table at 0xb66xxx (recorded) |
| `m71-w-chg-nr+2`, `m71-w-shot-nr+2`, `m71-w-shot-sh-2` | prepared, **not run** | step files exist; no output |
| `m71-w-shot-base-envconflict` | failed first attempt, kept | sourced env.sh before the experimental runner (wrong native module) |

## The chain (X100T 1.11), from register back to source

1. **MMIO write:** 0x97dff4(shadow r0, descriptors r1, count r2) copies words using 12-byte descriptors {u32 MMIO
   destination, u32 shadow offset, u16 count}. Its store at 0x97e034 is the only still-engine writer observed. The
   twin 0x97e068 copies MMIO back into the shadow.
2. **Groups:** 43 call sites, all decoded (reg-groups.json). Gain group 0x93dc34 (table 0xb5f5cc, 6 descriptors
   including FFF44100 x1 and FFF44108 x11). Luma NR group 0x93df08 (0xb5f614, 12 descriptors from FFF44000).
   Dither 0x93d7b4 (FFF44300). Wide chroma 0x93e1ac (FFF4462c). Modes 0x93b260 (FFF44500).
3. **Dispatch:** wrappers 0x93dc6c (gain) and 0x93df40 (luma) are called from the upload dispatcher 0x10cad7c(mask),
   whose only caller is 0x10935e4. Shadows: gain 0x1532668, luma 0x15328f0.
4. **Encoder:** 0x93d93c(shadow, params) packs header bytes into bitfields, and 22 u16 values from params+8 into
   13-bit fields, two per word, into FFF44108–130.
5. **Values:**
   * 0x109bf18(out, keyA, keyB, t) looks both keys up with 0x93b4cc and blends them per field:
     out[i] = A[i] + (((B[i] − A[i]) · t + 0x40) >> 7).
   * Its callers can also use 0x93b4cc directly, depending on a mode byte.
   * Keys come from property reads (0x947ad0) indexed through the halfword tables at 0x1438200, 0x1437e6c and 0x1437a24.
   * t is the byte at context +0x19c.
6. **Source:**
   * The keyed grid at 0xb6289c has 236 entries, each a u32 key followed by 22 u16 gains.
   * Keys 0–99 are HL index × 20 + SH index × 4 + variant, with index order (0, −1, −2, +1, +2).
   * Every M70 gain word set matches exactly one key, all with variant 1 (gain-grid.json).

## Not established

* What selects the variant (key % 4).
* How the context's t is set for a given shot.
* The property ids behind the key tables.
* The NR parameter source upstream of the luma encoder.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
