# X100T milestone 27: menu ABI and compatibility experiment

*X100T research and development by Bryce Joles. The menu ABI claims under test are by andywot (a private upstream change, draft) on Jake Teton-Landis's private upstream repository/FujiMod menu library.*

2026-11-18. **Static and emulator evidence only. No camera.**

## Choice of experiment

The brief offered five options. I chose **B: independently checked X100T menu ABI structures**.

- It verifies the most important new upstream technical claim.
- It sits directly under our working film picker, native rows, nested menus and C1–C7 recall.
- It adds no emulator models, so the recipe system cannot regress.

Option A (controls) depends on a dial direction we have not located. Option C (EVF, ND) depends on unmerged upstream board models.

## Implementation (host only, no upstream code)

| Part | Location |
|---|---|
| Static derivation | `src/x100t_dev/menu_abi.py` |
| Read-only post-run memory option | `src/x100t_dev/still_effects.py` `--peek` |
| Tests | `tests/test_m27_menu_abi.py`: 10 static + 3 runtime (host tier) |
| Runtime records | `reports/custom-run/m27-abi-{closed,open,row}` |
| Static record | `reports/m27-prov/menu_abi_disasm.txt` |

**How the derivation works.**

- It scans the hash-verified image for instruction shapes, using a MOVW/MOVT encoding prefilter, then decodes with Capstone. It never looks up addresses.
- It requires exactly one cursor-reset routine.
- It checks that the routine's callee is a byte-fill memset.
- It reads the cursor base, cleared size, roots table, root span, children offset and saved-key offset from instruction fields.
- It finds every getter of the cursor block, and requires one that reads the last word.

**Result:**

| Field | Value | Evidence |
|---|---|---|
| Cursor | `0xc8c0e0`, 0x1354 bytes | reset `0x8a1118`, size at `0x8a1128`, memset `0x9c312c` |
| Roots | 182 at `0xb5929c`; 62 empty, including 83 (SAVE DATA) | span at `0x8a1134` |
| Children | node +0x20 | `0x8a1144`; valid tables for 118 of 120 live roots at +0x20, and none at +0x18, +0x1c or +0x24 |
| Saved keys | cursor +0xfd0, 182 words | `strne r2,[r4,#0xfd0]` |
| Getters | +0x1250, +0x1348, +0x134c, +0x1350 | movw/movt/ldr shape |
| Active | +0x1350 (last word) | runtime: 0 with the menu closed, 1 with it open |
| Node size | 40 ≤ size ≤ 44 (static bound); 44 per the located descriptor and our runtime film menu | closest distinct root nodes are 44 bytes apart |

**Runtime.** Three fresh boots read the cursor block with `--peek` after the run ended:

| Cursor field | Closed | Open | Open, row 5 |
|---|---|---|---|
| +0x1350 (active) | 0 | 1 | 1 |
| +0x0 (node) | 0 | SHOOTING root | SHOOTING root |
| +0x8 (row) | 0 | 0 | 5 |

Navigation writes the history region starting at +0x12a8, immediately after the 182 saved keys.

**Adversarial tests.** Four mutated-firmware cases each make the derivation refuse:

- memset replaced by a plain store;
- root span that is not whole words;
- missing getter;
- broken reset shape.

## What this improves

- **Native menus, the film picker, C1–C7 and the recipe editor UI.** Their node layout is now confirmed by instruction evidence rather than inherited facts. `film_menu.NODE_CHILDREN` equals the derived offset, and a test enforces it.
- **The Q menu and Fn button.** The located Q/Fn descriptor ABI that blocked our M4 FujiMod build is now known exactly. Applying it inside a FujiMod build still needs the lib/menu port. Not done here.
- **Future editor or menu-order work.** It can rely on `menu_abi.derive()` rather than hard-coded constants.

## Acceptance (§8 of the brief)

`tests/test_m27_recipe_regression.py` checks four fresh M27 boots with the modified harness against their M26 runs:

| Run | Covers | Matches M26 |
|---|---|---|
| `key7` | seven-slot card, C7 recall | readback, transaction result, recipe status |
| `iso1` | ISO/DR acceptance | same |
| `mix1`, `iso5` | stock-rule refusal and rollback to the stock slot | same |

Other criteria:

- **Invalid recipes rejected:** unchanged tests (`test_m25_recipe_editor`, M26 recall tests).
- **Image fixtures:** no fixture or film code changed. The full regression includes every image test.
- **ISO 2500 limit:** the `0xfff30004` shot stop is **still unresolved**. It was not modeled or faked.

## Not done (bounded)

- The node size is bounded, not derived exactly.
- Plain-list kinds are not verified; a private upstream change assumes them too.
- No FujiMod build was attempted with the new ABI.
