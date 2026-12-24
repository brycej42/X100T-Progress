# X100T M83 — NOISE REDUCTION (Track H, B-02)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification by level:

| Level | Status |
|---|---|
| Field +0x48C | **VERIFIED** (static and native) |
| Menu → stored | **VERIFIED** (native, M83 build) |
| Stored → effective | **VERIFIED** (M73 stock trace; unchanged writer) |
| Effective → output | **BLOCKED** (B-02, unchanged) |

No NR level was added. Beyond −2 and +2 there are no stock coefficients and no verified table entries: no array
index was extended and no coefficient was invented.

## 1. Field (a private upstream change: ui_input_settings + 0x48C = 0xca2b90)

`reports/m83_tools/static_checks.py` finds every access to `[0xca2704 + 0x48c]` built from a movw/movt base. There
are three sites, all 32-bit:

| Site | Access |
|---|---|
| 0x900f70 | a word store to offset 0x48c: the only store |
| 0x900f1c | a word load from offset 0x48c |
| 0x108ca84 | a word load from offset 0x48c |

Pinned by `tests/test_m83_evidence.py::test_noise_reduction_field_is_one_word_at_0x48c`.

## 2. Menu → stored (native, image 320,700 B)

SHOOTING MENU 2 > NOISE REDUCTION through native keys. Every run dumps ui_input_settings (0x800 B) after its key
script. The stored value is the word at +0x48C:

| Run | Menu choice | Stored |
|---|---|---|
| m83-pt-neutral-off, m82-st-every-l32 | (0) STANDARD (default) | 2 |
| m83-probe-nr-m2 | (−2) LOW (screen drive-14) | 0 |
| m83-probe-nr-p2 | (+2) HIGH | 4 |

Stored = level + 2, range 0–4.

The M83 NR probes asked for the still-engine bank watch (`--watch-bank`). It refused at the shot: "Another bus
transaction observer is active", because native mode already holds the observer. No shot was taken, so the effective
words below come from M73.

## 3. Stored → effective (M73, X100T_M73_NOISE_REDUCTION.md)

Changing NR changes exactly FFF44010 and FFF44014, plus FFF44300 bit 16, which stock clears at +1 and +2 at ISO 200
and 800 (and at every level at ISO 3200). All are written by pc 0x97e034. At ISO 200 the strength s is 0, 79, 150, 208
and 253 for −2 to +2. The mod hooks this writer at its entry, 0x97dff4 (`REGISTERS` in `still_effects.py`). M83's
source changes (B-26 recipes, a private upstream change kernel words) touch neither that hook nor the NR field.

## 4. Effective → output

B-02 is unchanged: the experimental still model keeps the spatial-filter words but does not apply them. An NR
photograph cannot yet be shown to differ by level in the emulator.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
