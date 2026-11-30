# X100T setter symbol audit

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Comparison of the 12 recorded `ui_input_set_*` errors. All values come from the stock bytes and the Ghidra 12.1.4 corpora.
Fresh run of Jake's location logic: **the same 11 wrong addresses reproduce**, and `ui_input_set_af_area_size_y` comes back unresolved.

| Symbol | X70 trace and callers | Recorded X100T: bounds, code, callers | Corrected X100T: bounds, code, callers | Caller profile score (recorded / corrected) | Confidence |
|---|---|---|---|---|---|
| `ui_input_set_ae_af_lock` | `0x8fd808` `eModeAeAfLock`; 4 callers | `0x9009c8–0x900a37` (112 B); `eReleaseFocusPrioritySaf`, store `0xca2704+0xd4`; 2 callers | `0x902610–0x90267f` (112 B); `eModeAeAfLock`, store `0xca2704+0xb0`; 2 callers | 0.237 / 0.855 | High: trace and callers agree |
| `ui_input_set_ae_af_lock_status` | `0x8fd798` `eAeAfLockStatus`; 12 callers | `0x9027ec–0x90285b` (112 B); `eNtPal`, store `0xca2704+0x120`; 2 callers | `0x9025a0–0x90260f` (112 B); `eAeAfLockStatus`, store `0xca2704+0x114`; 10 callers | 0.689 / 0.748 | High: trace and callers agree |
| `ui_input_set_af_area_size_y` | `0x8fd6cc` `ubAfAreaSizeY`; 3 callers | `0x900568–0x9005d7` (112 B); `eFlashMode`, store `0xca2704+0x14`; 4 callers | none | 0.855 / None | Medium: no X100T trace string |
| `ui_input_set_af_assist_led_mode` | `0x8fdba4` `eAfAssistLedMode`; 4 callers | `0x902afc–0x902b6b` (112 B); `eEleZoom`, store `0xca2704+0x13c`; 2 callers | `0x9029ac–0x902a1b` (112 B); `eAfAssistLedMode`, store `0xca2704+0x130`; 4 callers | 0.763 / 0.786 | High: trace and callers agree |
| `ui_input_set_aspect` | `0x8fbe18` `eAspect`; 7 callers | `0x900e98–0x900f07` (112 B); `eCcdRaw`, store `0xca2704+0x68`; 7 callers | `0x900db8–0x900e27` (112 B); `eAspect`, store `0xca2704+0x64`; 7 callers | 0.878 / 0.878 | High on trace; callers inconclusive |
| `ui_input_set_camera_flash_mode` | `0x8fb5c8` `eFlashMode`; 4 callers | `0x903ecc–0x903f3b` (112 B); `eExtFlashTtl`, store `0xca2704+0x18`; 5 callers | `0x900568–0x9005d7` (112 B); `eFlashMode`, store `0xca2704+0x14`; 4 callers | 0.756 / 0.756 | High on trace; callers inconclusive |
| `ui_input_set_ccd_raw` | `0x8fbef8` `eCcdRaw`; 7 callers | `0x900f78–0x900fe7` (112 B); `eSharpness`, store `0xca2704+0x6c`; 3 callers | `0x900e98–0x900f07` (112 B); `eCcdRaw`, store `0xca2704+0x68`; 7 callers | 0.836 / 0.836 | High on trace; callers inconclusive |
| `ui_input_set_cont_mode` | `0x8fb404` `eContMode`; 6 callers | `0x900418–0x900487` (112 B); `eMacroMode`, store `0xca2704+0x10`; 5 callers | `0x9003a8–0x900417` (112 B); `eContMode`, store `0xca2704+0xc`; 7 callers | 0.743 / 0.755 | High: trace and callers agree |
| `ui_input_set_disp_mode` | `0x8fd308` `eDispMode`; 4 callers | `0x90410c–0x90417b` (112 B); `eOvfEcoPower`, store `0xca2704+0xf0`; 1 callers | `0x9021c8–0x902237` (112 B); `eDispMode`, store `0xca2704+0xe4`; 4 callers | 0.62 / 0.746 | High: trace and callers agree |
| `ui_input_set_focus_mode` | `0x8fb8d8` `eFocusMode`; 3 callers | `0x900aa8–0x900b17` (112 B); `eaPixel`, store `0xca2704+0x54`; 6 callers | `0x900878–0x9008e7` (112 B); `eFocusMode`, store `0xca2704+0x50`; 3 callers | 0.786 / 0.786 | High on trace; callers inconclusive |
| `ui_input_set_iso` | `0x8fc438` `eISO`; 4 callers | `0x9031fc–0x90326b` (112 B); `eModeFsim`, store `0xca2704+0x88`; 4 callers | `0x901368–0x9013d7` (112 B); `eISO`, store `0xca2704+0x84`; 4 callers | 0.717 / 0.717 | High on trace; callers inconclusive |
| `ui_input_set_ui_disp_face_detect_mode` | `0x8fcb38` `eUiDispFaceDetectMode`; 5 callers | `0x902bdc–0x902c4b` (112 B); `eSynthesizedRedEyeSave`, store `0xca2704+0x480`; 2 callers | `0x901a68–0x901ad7` (112 B); `eUiDispFaceDetectMode`, store `0xca2704+0x470`; 5 callers | 0.741 / 0.756 | High: trace and callers agree |

## Reading the evidence

- Caller count equals X70's for the corrected address in 8 of 11 cases, and for the recorded address in 2.
- The caller profile compares what callers call. Setters sharing a dispatcher tie, so a tie is not evidence against a correction.
- No correction scores below its recorded address.
- The trace string is the primary evidence. Caller evidence is supporting and rests on shape-pair candidates.
- Only `0x9031FC` is also proven by execution. The other corrections are static.

## Full caller lists

`reports/setter-comparison.json` holds every caller address and bound.
