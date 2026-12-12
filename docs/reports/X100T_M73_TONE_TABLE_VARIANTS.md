# X100T M73 — tone-grid key selection, variants and keys 200–224

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track A. Static analysis of the stock X100T 1.11 image plus experimental-emulator runs. **Status: the key layout is decoded and tied to the firmware's own tables; keys 200–224 are narrowed to the live-view path; the four variants are dynamic-range selected.**

## How the still path chooses a grid key

Disassembly: `reports/m73-prov/dis-109bf60.txt`, `dis-109c3a0.txt`, `dis-109c600.txt`, `dis-state-getters.txt`. Decoder: `reports/m73_tools/keymap.py`, output `reports/m73-prov/keymap.txt`.

* **Adjustment-data byte** 0x947ad0(id) = byte[*(0xBE0748) + 0x9479b4(id)]; ids below 0x19000 map to themselves. At runtime the pointer is **0x42068000** (M62 recorded 0x42063000; the first dump at that base was wrong and was redone). The 64 KiB block is `reports/m73-prov/cfg-42068000.bin` (sha256 `f46d3986…4947`, run `m73-k-dump2`, two dumps identical).
* **Key** 0x109bf8c(code, variant) = cfg[T[(code − 1) × 6 + variant]], T = u16[] at 0x1438200.
* **Code** 0x109c0fc = cfg[u16 0x14385cc[(m − 1) × 25 + HL input × 5 + SH input]], stock input order +2, +1, 0, −1, −2.
* **Mode m** = cfg[0x1437e08[row × 10 + state[0x108]]] (0x1437bd4 / 0x1437a10 when state[0x128] = 7). Rows 0 and 1: [1,1,1,1,2,2,2,2,1,1]; row 2: [4,4,4,4,5,5,5,5,4,4]; row 3: all 3; row 4: all 6.
* **Row** 0x9e0988: state[0x144] ∈ {5, 6} → 2; {3, 4} → 4 if [0xdc] = 1 else 3; {1, 2} → 1; otherwise [0x1d8] = 1 and [0x1dc] set → 2 if [0xdc] = 1 else 1; else 0.
* **Variant** 0x9e0cac: [0x158] = 1..4 → 2..5, else 1; [0x1a0] = 2 with [0x230] set → 0.

## Decoded layout

| m | Keys | Layout | Variants |
|---|---|---|---|
| 1 | 0–99 | 20 × HL index + 4 × SH index + variant | 0–3; 4 and 5 repeat 3 |
| 2 | 100–199 | 100 + the same | 0–3; 4 and 5 repeat 3 |
| 3 | 200–224 | 200 + 5 × HL index + SH index | none: all six variants give the same key |
| 4 / 5 / 6 | fixed neutral codes 1 / 26 / 51 | keys 0.. / 100.. / 200 | — |

Level index order: 0, −1, −2, +1, +2 (input +2, +1, 0, −1, −2 → index 4, 3, 0, 1, 2). This is exactly plan-d's decode (`key % 100 / 20`, `key % 20 / 4`, `(key − 200) / 5`, `(key − 200) % 5`; M72 had established it empirically). `tests/test_m73_tone_keys_and_recipe_cursor.py` now checks all 75 codes × 6 variants of the firmware tables against it.

## Variants are selected by dynamic range

Every measured gain table (`reports/m73_tools/measure.py`, all variants 0–3 of both blocks) matched the definition at exactly one variant, and the variant follows the development dynamic range recorded in the maker note (tag 0x1403):

| DR setting | ISO | Development DR | Variant | Runs |
|---|---|---|---|---|
| 100% | 200–3200 | (none) / 100 | 1 | M72 and `m73-q-iso*`, `m73-q-drauto-*` |
| AUTO (ISO 200) | 200 | — | 1 | `m73-q-drauto-*` (10) |
| 200% | 400 | 200 | **2** | `m73-q-dr200-*` (10, including stock stage A: key 62 at HL +1) |
| 400% | 800 | 400 | **3** | `m73-q-dr400-*` (10, including stock stage A) |

Variant 0 (state [0x1a0] = 2 with [0x230]) and variants 4–5 were not reached by any run. Variants 4 and 5 equal variant 3 in the tables, so the mod's decode covers them; variant 0 is a distinct key column that plan-d also decodes (key % 4 is not used), but no capture exercised it. Classification: **variants 1–3 verified, variant 0 decoded but unexercised.**

## Keys 200–224

* Rows 3 and 4 (m = 3 and m = 6) are looked up at S-press, before the live-view bank writes FFF19000–19838 (`m73-k-watch-hl+1`, `reports/m73-prov/consumers-hl+1.txt`): key 200, then key 220 five times at HL +2.
* Row 0 (key 81 at HL +1) precedes the still-engine writes FFF44000. Row 1 precedes the live view after the shot.
* So keys 200–224 program the **live-view** tone table (FFF19304–324), not the still engine. Under plan-c (keys 200–224 unmixed) and plan-d, the still-engine writes are identical (0 of 1,009 differ, `reports/m73-prov/planc-vs-pland-bus.txt`); live view FFF19304–324 differs (27 writes).
* In one brighter RAW+JPEG pair (`m73-k-raw-pc-b` vs `m73-k-raw-pd-b`, CFA mean level 2,263), the CFA differed in 5.27% of samples (max 37, equal mean level) and the JPEG by at most 12 (`reports/m73-prov/planc-vs-pland-raw.txt`). It is not the noise realization (position hashed, constant) and not edge dominated (6.7% vs 3.9%). The mechanism is **not isolated**.
* At the qualification exposure (1/500 s, f/8, CFA mean 412), the CFA is identical across HL +1, +1.5, SH −1, −1.5, both combinations and stock stage A (X100T_M73_TONE_QUALIFICATION.md).

Classification: **materially narrowed** (live-view path at S-press). Its photographic effect on capture is not established.

## Cross-body

The M71 matcher finds a single structural X70 1.10 hit for six of the seven key-selection routines; X70's `FUN_0109c814` reads `read_cfgdata_byte(u16 table[(code − 1) × 6 + variant])`, the same structure (X100T_M73_EXR2_RECONCILIATION.md).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
