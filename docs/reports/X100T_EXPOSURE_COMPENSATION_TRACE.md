# X100T exposure compensation trace

*FujiMod by Jake, whose controls design is the source of the dial mechanism below. X100T research and development by Bryce Joles.*

2026-11-10. Static analysis and Jake's documented X70 observations. Nothing here ran on a camera. **Decision: unsupported.**

## What the recipe key asks for

`exposure_compensation_thirds` is an integer from −9 to 9 in Jake's recipe schema (`lib/settings/schemas/recipe.schema.json` (private source), read only).

Jake's X70 recipes do not apply it either. `recipes_value_valid` accepts any value for `RECIPE_EV`, every apply loop stops before `RECIPE_EV` (`recipes/settings.c` (private source)), and the value is kept only as `recipes_status.ev_thirds`, described as "the load hint to the future UI" (`recipes/DETAILS.md` (private source)).

## How stock sets compensation

From Jake's controls design (`controls/DESIGN.md` (private source), observed on X70 1.10 in his RustBoard, 2026-10-17):

| Step | X70 routine |
|---|---|
| A dial notch arrives as a key event and sets one flag in an exclusive group | `ui_update_execution_setting_flags` |
| Readers ask which flag of the EV group is set | `ui_choose_first_flagged_preference_a`, which scans `ui_preference_candidates_a` through `ui_setting_mode_flag_is_set` |
| The flag becomes a signed step | `ui_preference_a_to_signed_step` |
| Stock applies it | `UI_SETP_EXPOSURE`, codes 18 to 0 for +3 to −3 EV |
| Startup replays the flags | `ui_replay_initialization_history` |

Jake records the consequence: when something other than the dial changes compensation while the dial is stock, "stock re-reads a stock dial's flags and would otherwise put the value back". His controls mod handles this by replacing the dial with a virtual one, answering the flag reads from the setting.

## X100T

| Fact | Value | Source |
|---|---|---|
| Setting `0x262` code table | 19 rows, codes 0 to 18, inputs −9 to +9 | X100T 1.11 table at `0xa8149c`, through the setting table `0xb58580` |
| Name `UI_SETP_EXPOSURE` = 610 (`0x262`) | Untrusted: from `facts.json` `menu_setting_names` | Not confirmed by a run |
| Physical dial range | Not established from firmware here | The code table's ±3 EV is wider than the body's dial is documented to be; which codes the X100T dial produces is Unknown |
| Dial key group, reader routines, replay | Not located on X100T | No X100T equivalent of Jake's control discovery exists |
| Dial input model in our emulator | None | The board profile has no EV dial; `dial_probe.py` models only a provisional command dial |
| A "C" position or menu value that frees compensation from the dial | None found | Unknown, not searched beyond the setting table |

## Behavior by mode

| Mode | Expected stock behavior | Evidence |
|---|---|---|
| P, A, S | Compensation follows the dial | Jake's X70 observation, inferred for X100T |
| M | Unknown | Not traced |

None of this was observed on X100T.

## Options considered

| Option | Verdict |
|---|---|
| Write `0x262` at recall through stock's save | **Refused.** Stock re-applies compensation from the dial's flags (X70 evidence), so the value would be silently replaced, or would contradict the dial's position. That is the override the milestone forbids |
| Virtual dial, as Jake's controls mod does | Out of scope. It needs the X100T key group, its reader routines and a dial input model, none of which exist |
| Read-only hint, as Jake's `ev_thirds` | Not added. There is no X100T recipe UI to show it, and an unread value in RAM informs nobody |
| **Unsupported** | **Chosen** |

## Implementation

`mod/x100t_fx_recipes.c`: the key must be an integer from −9 to 9, or the file is refused. A valid value is never applied and marks the recipe `partial`, counted in `RECIPE_SKIPPED_KEYS`. Before this milestone any JSON value was accepted.

Tests: `tests/test_parser_host.py`, `test_exposure_compensation_*`. A static test confirms the code (comments removed) holds neither `0x262` nor `0x263`.

## To change the decision

1. Locate the X100T EV key group and readers by matching Jake's X70 routines.
2. Model the dial in the emulator from its scanned inputs, and observe stock's writes per notch in P, A, S and M.
3. Only then consider a virtual dial. A camera measurement of the dial's codes is required before any claim.
