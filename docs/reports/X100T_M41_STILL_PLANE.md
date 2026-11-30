# X100T M41: still-pass target fields (2026-11-28)

Upstream `lib/still-passes/lib.json` (private source) (the private upstream repository `main`, read with `gh api`) declares six target fields. Upstream `PORTING.md` and `tools/bringup/mod_target.py` (the declared fields for a 4896-wide still pass) describe them. The X-E2 and X30 targets declare all of them. Upstream's X100T target (`targets/x100t-111.json` (private source)) declares only `uncached_alias`. a private upstream change reports the X100T still passes as blocked on `still_plane_max_width`.

M40 measured three of the five plane and timer fields. M41 identifies the other two, so **all five are now derived**. Each value is regenerated from firmware bytes or recorded runs by `reports/m41_tools/x100t_fact_package.py`, which writes `reports/m41-prov/x100t_fact_package.json`. Tests: `tests/test_m41_fact_package.py`.

| Field | Type, meaning (from upstream's docs) | X100T 1.11 | Status | Evidence |
|---|---|---|---|---|
| `still_plane_max_width` | int: the widest still plane a pass sees, in pixels | **4896** | measured (L 3:2) | the emulator warp-source plane at `0x46a0e7c0` (`src/x100t_dev/plane_probe.py`, `X100T_JPEG_SEAM.md`) |
| `still_plane_max_height` | int: the tallest still plane | **3264** | measured (L 3:2) | same plane |
| `still_plane_max_pitch` | int: bytes per plane row | **9888** | measured (L 3:2) | same plane; 4896·2 + 96 |
| `still_raf_preview_width` | int: width of the JPEG preview embedded in a RAF | **1920** | observed | two emulator RAFs (`reports/custom-run/raw-b/DSCF0001.RAF`, `raw-jpeg/DSCF0001.RAF`). Both have the magic `FUJIFILMCCD-RAW `, preview JPEG offset `0x94` and frame header 1920 × 1280 |
| `still_timer_reload` | int: reload value of the kernel's periodic timer | **30000** (`0x7530`) | static + observed | see below |
| `uncached_alias` | address bit that selects the uncached DRAM view | `0x40000000` | **inferred, not verified** | upstream's registry: "inferred from X70-family firmware". It is consistent with the X100T's `0x4xxxxxxx` data addresses (F03 `0x449c4000`, section table `0x408a0040`), and upstream's X100T `facts.json` `remote_menu.uncached_alias` is 1073741824. No cache test has been run |

## Timer reload derivation

X100T kernel code, `kernel` region:

In the kernel region, at `0x40c3c`–`0x40c48`, the code forms the timer block address `0xfff91fff` from a complemented immediate and stores r3 to the control register `0xfff91008`. It then loads the constant `0x7530` (30000) and stores it to the reload register `0xfff91004`.

The same reload appears in the tick arithmetic at `0x40bd4`. The emulator's `exr2-system-timers` device reports reload 30000 in the `m38-crash-fixed-state-full` state dump. The emulator models this register and does not invent the value: the firmware writes it.

## Not a still-pass field: `kernel_tick_word_address`

The X-E2 target declares `kernel_tick_word_address` (`0xfff004c4`), but it is not among the fields lib/still-passes requires. The X100T kernel never forms that address. **It stays UNKNOWN.** The evidence missing is a kernel read of a free-running tick word. Upstream's X100T `facts.json` lists `kernel_timer_current` at `0xfff91000`, the timer block above, and `diagnostic_trace_tick_register` at `0xfff00c04`, both graded `reference-verified`. Upstream may already cover this need in a different form.

## Symbols lib/still-passes also needs

These come from upstream's X100T `facts.json` (`main`, blob `177f093f`), not from this project. All ten are located there:
- `metadata_request_states`
- `metadata_begin_compression`
- `metadata_start_compression`
- `image_primary_completed`
- `stream_dispatch_job`
- `diagnostic_trace_tick_register`
- `kernel_timer_current`
- `ui_input_settings` (`0xca2704`, the same base our per-mode setters store into)
- `playback_display_convert_properties`
- `app_fill_bytes`

We did not re-derive them in M41.

## Limits

- The plane fields were measured for L 3:2 only, plus the RAW+JPEG preview. Upstream asks for the maximum over every IMAGE SIZE, aspect and RAW+JPEG. L 3:2 is the largest X100T still size, so it should be the maximum, but M, S and 16:9 or 1:1 were not measured.
- Every value is emulator-observed or static. None is hardware-verified.
- The fields alone do not unblock the still passes. The libraries lib/still-passes pulls in (core1-job, cpu-cache, effect-arena `layout-9888`, still-fused `targets`) must also accept the X100T. That is upstream's selection work, listed in `X100T_M41_UPSTREAM_CONTRIBUTION.md`.
