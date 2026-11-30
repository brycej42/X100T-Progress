# X100T milestone 12: effect performance

*Grain and Color Chrome by Taylor Chapman; Halation from Christopher Rudmin and MariMul's imaging research as ported in FujiMod; FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Emulated guest cost, not physical time. Runs `reports/m12-fx/fx-all` and `reports/m12-fx/fx-none` (logs beside them): three shots each from one fresh boot, same settings throughout, so the first pass builds every table and the next two reuse them. Pass boundaries come from the mod's entry and exit counters (`run.json` → `passes`). Virtual ticks are 12,000,000 per second.

## Measured (VERIFIED THROUGH EMULATION)

| Run | Pass | Guest instructions | Virtual ticks | Virtual time |
|---|---|---|---|---|
| `fx-all` (Grain, Chrome, Halation on) | 1 (builds tables) | 680,000,000 | 22,436,785 | 1.870 s |
| | 2 (cached) | 649,000,000 | 21,453,829 | 1.788 s |
| | 3 (cached) | 648,500,000 | 21,444,545 | 1.787 s |
| `fx-none` (all off) | 1–3 | 500,000 each | about 22,000 each | about 2 ms |

Instruction counts are sampled at 500,000-instruction resolution.

## Derived

| Quantity | Value | Class |
|---|---|---|
| Full table build (Chrome + Halation + grain caches) | about 31,000,000 instructions, about 983,000 ticks (82 ms virtual) | Pass 1 − pass 2; an upper bound, since pass 1 may also pay other first-use costs |
| Share of an effects pass | about 4.8 % of instructions, 4.6 % of virtual time | |
| Effects pass when cached | about 649 M instructions, 1.79 s virtual | |
| Rebuild-every-shot strategy (candidate 4) | +31 M instructions per shot | Projection from the above |

## Output equality

No strategy was implemented, so no output changed. The three `fx-all` photos and three `fx-none` photos are this milestone's references for any later change (`reports/m12-fx/*/DSCF000[1-3].JPG`, hashes in `run.json`).

## Not measured

- Per-table split of the 31 M (Chrome against Halation against grain): would need one run per effect. Not run; the total already decides candidate 4.
- Physical time: the emulator's instruction rate is not the X100T's. Physical cost is UNKNOWN.
- Cache and DMA effects on hardware: not modeled.

## Menu performance

See `X100T_M12_SIXTEEN_FILM_RELEASE_GATES.md` (gate 18), runs `reports/m12-menu/`.
