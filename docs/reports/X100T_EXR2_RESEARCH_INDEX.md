# X100T EXR II research index (M71, extended in M72–M87)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Machine-readable companion: `X100T_EXR2_RESEARCH_INDEX.json` (44 assets, every field the M71 brief names). M72 added assets 20–22 and
updated 19 (X100T_M72_EXR2_RESEARCH_EXPANSION.md). M73 added 23–25 and updated 19 (X100T_M73_EXR2_RECONCILIATION.md). M74 added 26–29
(X100T_M74_EXR2_RECONCILIATION.md). M75 added 30–33 (X100T_M75_EXR2_GEOMETRY_RECONCILIATION.md). M76 added 34–35 (X100T_M76_EXR2_RECONCILIATION.md). M77 added 36–38 (X100T_M77_UPSTREAM_DELTA_INDEX.md). M78 added 39–44 (X100T_M78_UPSTREAM_RECONCILIATION.md).
Generator: the M71 scratch index script (its output is the JSON; this table is derived from it). No Deep Research, no
network, no protected repository written: the private upstream repository was read only, its LFS pointers were not materialized.

## Status vocabulary

DISCOVERED (named only) · INSPECTED (read; no byte-level match) · MATCHED (byte-level or masked-signature match,
X100T_M71_FUNCTION_MATCHING.md) · RUNTIME VERIFIED (observed executing in an emulator) · INCOMPATIBLE · UNAVAILABLE
(no bytes locally) · PERMISSION UNKNOWN.

## What is actually available locally

* **X100T 1.11**: the verified stock image, unpacked units, ELF and the experimental emulator. The only body with
  runtime evidence for the X100T.
* **X70 1.10**: real bytes (`firmware/mapped/`, 18,362,368-byte ELF), a matching decomp and symbol tables.
* **X-E2, X-E2S, X-T1**: symbol tables and notes under `decomp/firmwares/<id>/`; firmware is a 133-byte LFS pointer.
* **X100S, X-T10, X30, X20, XQ1, XQ2, X-A1, X-A2**: registry entries only (each an EXR Processor II body per the
  registry's generation field); firmware is a 133-byte LFS pointer. **UNAVAILABLE** for byte work. Materializing them
  would write to the private upstream repository, which this workspace treats as read only.

## Index

| # | Asset | Body | Subsystem | Status | Applicability | Limits |
|---|---|---|---|---|---|---|
| 1 | X100T 1.11 firmware | X100T | whole image | RUNTIME VERIFIED | target | firmware bytes, unpacked units, ELF, corpus (workspace) |
| 2 | X70 1.10 firmware | X70 | whole image | MATCHED | cross-body reference | firmware/mapped (sections, overlays, ELF), corpus, matching decomp |
| 3 | X100S 1.21 firmware | X100S | whole image | UNAVAILABLE | cross-body reference | LFS pointer only (133 bytes); no decomp |
| 4 | X-E2 4.11 firmware | X-E2 | whole image | INSPECTED | cross-body reference | LFS pointer only; decomp/firmwares/xe2-411 symbol tables |
| 5 | X-E2S 1.11 firmware | X-E2S | whole image | INSPECTED | cross-body reference | LFS pointer only; decomp/firmwares/xe2s-111 symbol tables and notes |
| 6 | X-T1 5.52 firmware | X-T1 | whole image | INSPECTED | cross-body reference | LFS pointer only; decomp/firmwares/xt1-552 symbol tables |
| 7 | X-T10 1.31 firmware | X-T10 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 8 | X30 1.03 firmware | X30 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 9 | X20 1.03 firmware | X20 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 10 | XQ1 1.21 firmware | XQ1 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 11 | XQ2 1.01 firmware | XQ2 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 12 | X-A1 1.50 firmware | X-A1 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 13 | X-A2 1.30 firmware | X-A2 | whole image | UNAVAILABLE | cross-body reference | LFS pointer only; no decomp |
| 14 | X70 descriptor copy pair image_registers_read / image_registers_write | X70 | EXR II still engine upload | MATCHED | SEMANTICALLY EQUIVALENT to X100T 0x97dff4 / 0x97e068 (masked 12-word signature, both directions) | X70 names are the decomp's inferred names |
| 15 | X70 processing_configure_curves | X70 | tone curve encoder | MATCHED | SEMANTICALLY EQUIVALENT to X100T 0x93d93c | encoder only; the X70 key/blend routines were not matched |
| 16 | X70 aspect-ratio mod (encoder-crop contract) | X70 | JPEG encode geometry | INSPECTED | REFERENCE ONLY | X70 addresses; not transferred |
| 17 | X70 noise-reduction mod design | X70 | still-engine NR words | INSPECTED | REFERENCE ONLY | no pixel model in the emulator |
| 18 | Emulator EXR II still processor model | X-E2S/X70 (modeled) | still processor | RUNTIME VERIFIED | validation basis for tone, not for NR | spatial filtering and NR not modeled |
| 19 | X100T tone grid and stock blend | X100T | tone (HIGHLIGHT/SHADOW) | RUNTIME VERIFIED | target | M73: key layout and variant (= development DR) decoded; variant 0 not exercised; keys 200–224 program live view at S-press |
| 20 | X70 tone grid 0xb5f89c | X70 | tone (HIGHLIGHT/SHADOW) | MATCHED | byte-identical to X100T 0xb6289c (236 entries) | data only |
| 21 | X70 grid lookup FUN_00938660 | X70 | tone (HIGHLIGHT/SHADOW) | INSPECTED | STRUCTURALLY EQUIVALENT to X100T 0x93b4cc; 8 call sites, 2/2/1/3 | pseudocode only; no masked-signature hit; not executed |
| 22 | X70 two-key blend FUN_0109e690 | X70 | tone (HIGHLIGHT/SHADOW) | INSPECTED | STRUCTURALLY EQUIVALENT to X100T 0x109bf18 | pseudocode only; no masked-signature hit; not executed |
| 23 | X70 tone key FUN_0109c814 | X70 | tone (HIGHLIGHT/SHADOW) | MATCHED | SEMANTICALLY EQUIVALENT to X100T 0x109bf8c: `read_cfgdata_byte(table[(code − 1) × 6 + variant])` | masked signature plus pseudocode; not executed |
| 24 | X70 tone code, dispatcher, blend-key, state getters | X70 | tone (HIGHLIGHT/SHADOW) | MATCHED | probable structural matches (0x109e874, 0x109ed0c, 0x109e758, 0x9dda30, 0x9ddd54) | masked signature only |
| 25 | X100T command dial | X100T | input | RUNTIME VERIFIED | target: approved catalog encoder, experimental `ROT` | physical dial not exercised |
| 26 | EXR II face detector, declared empty results | X-E2S latency, X100T target | face detection / bracket completion | RUNTIME VERIFIED | target: completes FILM SIMULATION BKT in stock and plan-f | latency 223,200 ticks measured on X-E2S, not X100T; no detections |
| 27 | Sensor focus latch and lens defocus | model | capture | RUNTIME VERIFIED | target: explains the M73 plan-c RAW difference | emulator model only |
| 28 | Camera power-on with kept media | all | power / persistence | RUNTIME VERIFIED | target: stock power-off writes, mod FXSETS restore | inputs and controls reset by the model; runner re-asserts them |
| 29 | Burst frames record without passes (Taylor's still-passes rule) | X100T | still effects | RUNTIME VERIFIED | target: CONTINUOUS frames skip mod passes; brackets do not | policy, not a hardware limit |
| 30 | X70 JPEG encode window routines | X70 | JPEG encode geometry | MATCHED | SEMANTICALLY EQUIVALENT to X100T 0x1cadd50, 0x1caf310, 0x1167f24, 0x11c5430, 0x97ea1c | unique 12/16-word masked windows; no address transferred |
| 31 | X100T IMAGE SIZE encoder crop (65:24, 4:3, 5:4) | X100T | JPEG encode geometry | RUNTIME VERIFIED | target | emulator only (B-01); RAW not cropped |
| 32 | X70 framing library (guides, masks, live-view scale) | X70 | live-view overlay | INSPECTED | REFERENCE ONLY | drawing routines have no X100T byte match (B-15) |
| 33 | X100T live-view scale and overlay-dimension routines | X100T | live-view overlay | MATCHED | ADAPTABLE | matched (0x96b078, 0x1204fd8, 0x19ac448), not exercised |
| 34 | X100T stock keyboard engine | X100T | text entry | INSPECTED | REFERENCE ONLY | no caller buffer; wireless-only host (0x107c714, 0x107b2c4) |
| 35 | X100T menu list framework as a text-entry controller | X100T | text entry / recipe management | RUNTIME VERIFIED | target | emulator only (B-01); RENAME RECIPE; M77 NAME RECIPE |
| 36 | Eye sensor as a two-byte status-frame input (serial_status_input) | X100T | view mode / eye sensor | RUNTIME VERIFIED | target | experimental build 5 only; emulator only (B-01) |
| 37 | MT5931 virtual access point, PC and phone (fujimod a private upstream change, a private upstream change) | X100T | wireless | INSPECTED | target | screens reached on build 5; no connection established; phone only on Board.from_inputs |
| 38 | X100T configuration pointer (cfgdata_location) for the ADC-ladder controls | X100T | controls / emulator catalog | RUNTIME VERIFIED | target | absent upstream at the cutoff; local P12 (B-19) |
| 39 | VIGNETTE engine (lib/tone-effects with a private upstream change) | X70 / X-E2S (upstream); X100T (here) | still effects | RUNTIME VERIFIED | target | emulator only (B-01); no menu row; local use, redistribution not established |
| 40 | X100T NOISE REDUCTION menu nodes and key tables (a private upstream change) | X100T | noise reduction | INSPECTED | ADAPTABLE | static, upstream; levels below -2 unverifiable (B-02) |
| 41 | SMOOTH SKIN band split (lib/smooth-skin) | X100VI-fitted; EXR II width | still effects | INSPECTED | ADAPTABLE | measured cost only; not integrated |
| 42 | Proposed X100T rows for four added films (a private upstream change) | X100T | film simulation | INSPECTED | REFERENCE ONLY | compared only; no camera reference (B-06) |
| 43 | Phone and capability reply through open_camera (P14; candidate builds 7, 8) | X100T | wireless | RUNTIME VERIFIED | target | phone attaches; no hosting, no association |
| 44 | Browser-camera overlay for X100T at fujimod 4ecd0dcc / 22341bb0 | X100T | wireless / emulator catalog | INCOMPATIBLE | target | audio node conflicts with the body (P13); no power-on settings record |
| 45 | Playback size table and reader (0x1390bc0, 0x10616f4); added sizes absent (a private upstream change) | X100T | playback | RUNTIME VERIFIED (stock card files) | target | cause of the greyed RAW CONVERSION; no correction yet |
| 46 | B-20 is stock AUTO POWER OFF (2 MIN → about 102 s; 5 MIN → about 282 s; OFF → none) | X100T | power | RUNTIME VERIFIED | target | legitimate shutdown; build 9 models the supply drop |
| 47 | Playback allowed-pairs table 0x1e947b4 (overlay 4b) and its identity callers; 0x1390bc0 is the wireless/print classifier (M79 correction) | X100T | playback | RUNTIME VERIFIED | target | opt-in hooks; RESIZE of added sizes stalls (B-21) |
| 48 | Build 9 runner hang location: native Board.screenshot after AUTO POWER OFF | X100T | emulator harness | RUNTIME VERIFIED | target | faulthandler dumps; not corrected (B-22) |
| 49 | Record group 0x22 shot lease 2,466,592 B; heap break 0xdf9000-0xe1b000 across stages | X100T | memory | RUNTIME VERIFIED | target | emulator-observed; not physically qualified |
| 50 | JPEG encoder size table 0x1cbbe20 (12-byte rows, 29 rows; lookup 0x1cb66fc; unknown size halts at 0x1cb6b2c) = B-21 | X100T | playback / encoder | RUNTIME VERIFIED | target | opt-in index hook at 0x1cb6b08/0x1cb6c60 (X100T_M81_NATIVE_RESIZE.md) |
| 51 | X100T RAFData layout (tenth record 0xC000, 21,984 B; pairs +0x10, code +0xd4, JPEG h/w +0x1388); records written before the JPEG crop (0x1cb5d18 → 0x1ca7998) | X100T | RAF | RUNTIME VERIFIED | target | opt-in letterbox rewrite; emulator conversion ignores RAFData crops (B-25) (X100T_M81_RAF_GEOMETRY.md) |
| 52 | Session power state before observation (build 10); AUTO POWER OFF, switch OFF/ON, wake | X100T | emulator harness | RUNTIME VERIFIED | target | B-22 resolved (X100T_M81_POWER_STATE_BINDING.md) |
| 53 | Smartphone first divergence: SET_BSS_INFO op mode 3 (P2P device), SSID length 0 | X100T | wireless | RUNTIME VERIFIED (M78 trace) | target | MT5931 model lacks P2P device mode (B-24) (X100T_M81_SMARTPHONE.md) |
| 54 | Stock RAW CONVERSION output geometry: every original (L/M/S, 3:2/16:9/1:1) develops to L 3:2 4896x3264; RAF crop ignored | X100T | RAW CONVERSION | RUNTIME VERIFIED (stage A, stock) | target | B-25 resolved, class A (X100T_M82_STOCK_RAW_BEHAVIOR.md) |
| 55 | X100T 1.11 ui_input setter pairs (84, by unique trace string) from a private upstream change c7d37600 | X100T | input / settings | STATIC VERIFIED | target | reference only; our 11 overrides agree (X100T_M82_SETTER_AUDIT.md) |
| 56 | Thumb-2 interworking under LLD: BL→BLX only for STT_FUNC; NOTYPE absolutes need typed trampolines | X100T | build | HOST VERIFIED | target | opt-in X100T_THUMB (X100T_M82_INTERWORKING_AUDIT.md) |
| 57 | EXR II kernel exception returns write the SPSR with `msr spsr_cf, rN` at 0x40360, 0x438f4, 0xd0360, 0xd38f4 (IT bits not restored); Thumb-2 code needs `cxsf` | X100T | kernel | STATIC VERIFIED; RUNTIME VERIFIED (peeks) | target | a private upstream change adapted for Thumb images only (X100T_M83_THUMB2_QUALIFICATION.md) |
| 58 | ui_input_settings +0x48C (0xca2b90) is NOISE REDUCTION, one 32-bit word stored as level + 2 (store 0x900f70) | X100T | NR | STATIC VERIFIED; RUNTIME VERIFIED (stored) | target | a private upstream change; B-02 unchanged (X100T_M83_NOISE_REDUCTION.md) |
| 59 | menu_tree_roots[0x77] = 0xa9f944 (drive root, setting 0x248); capture counter +0x16BC (ldrh, capped at 9999) | X100T | menu / drive | STATIC VERIFIED | target | a private upstream change; CUSTOM SETTINGS BKT deferred (X100T_M83_CUSTOM_SETTINGS_BKT.md) |
| 60 | RESIZE target list (M, S, 640) opens on S for every source; S from S is CANNOT EXECUTE | X100T | playback | RUNTIME VERIFIED | target | X100T_M83_NATIVE_PLAYBACK.md |
| 61 | overlay_draw_canvas_packet = 0x19aba94; grid bodies 0x1aa4f78, 0x1aa6d94, 0x1aa8bb0 run from REC 0x1c5a3c4 and half-press 0x1c5f964; no visible guide | X100T | framing | RUNTIME PARTIAL | target | B-15 narrowed (X100T_M83_NATIVE_FRAMING.md) |
| 62 | MakerNote builder 0x11c4f90 (r0 = capture stage) precedes each synchronized main encode; stages 0x1fc0ca60, 0x1fc0fd04, 0x1fc12fa8, 0x33c4 bytes each | X100T | capture | RUNTIME VERIFIED | target | B-27 resolved (X100T_M86_DEVELOPMENT_IDENTITY.md) |
| 63 | Capture stage fields: film +0x50c, COLOR +0x508, SHARPNESS +0x504, HIGHLIGHT +0x600, SHADOW +0x604, NOISE REDUCTION +0x528, drive +0x4a8, frame +0x16bc | X100T | capture | RUNTIME VERIFIED | target | X100T_M86_CUSTOM_SETTINGS_BKT.md |
| 64 | Main encode start 0x1cb52f4, begin 0x1cb57a4; the mod's pass runs between them | X100T | encoder | RUNTIME VERIFIED | target | X100T_M86_SCHEDULING.md |
| 65 | Dispatcher loop 0xf88434 (task 1, priority 6); the effects run on task 27, priority 9 | X100T | scheduling | RUNTIME VERIFIED | target | X100T_M86_SCHEDULING.md |
| 66 | Phone copy size is read at 0x1d315ac, 0x1d32280 and 0x1d33250; added ratios fall back to 2048x1536 | X100T | wireless | RUNTIME VERIFIED | target | B-29 (X100T_M86_WIRELESS_TRANSFER.md) |
| 67 | Phone transfer limit 12,288,000 bytes; above it stock shows CANNOT BE TRANSMITTED and ends the session | X100T | wireless | RUNTIME VERIFIED | target | X100T_M86_WIRELESS_TRANSFER.md |
| 68 | Phone copy size is chosen at 0x1d30bdc from the packed ratio word; stock knows 4:3, 3:2, 16:9 and 1:1 | X100T | wireless | RUNTIME VERIFIED | target | X100T_M87_WIRELESS_GEOMETRY.md |
| 69 | Film bracket clones the captured stage at 0x119eb30 and 0x119eb34 before any development | X100T | capture | RUNTIME VERIFIED | target | X100T_M87_CUSTOM_SETTINGS_BKT.md |
| 70 | Live overlay: one routine per display (table 0x1c7fcdc); grids 0x1aa8bb0 rear, 0x1aa4f78 finder, 0x1aa6d94 upright finder, 0x1aaa9cc | X100T | display | RUNTIME VERIFIED | target | X100T_M87_FRAMING.md |
| 71 | Overlay packets: 0x19ab938 clears 112 bytes, 0x19aba94 draws; solid block 0xff000919 (lib/framing, Jake Teton-Landis; X100T by itsties, a private upstream change) | X100T | display | RUNTIME VERIFIED | target | X100T_M87_FRAMING.md |

## Limits

* "SEMANTICALLY EQUIVALENT" for the X70 pair rests on a masked 12-word signature plus the decomp's names, not on
  execution on the X70.
* The X70 decomp names are inferred names.
* No address was transferred to the X100T because of a processor-family match.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
