# X100T M82 — Input setter audit against a private upstream change

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: **VERIFIED (static)**. Tool: `reports/m82_tools/setter_audit.py` →
`reports/m82-prov/upstream/setter-audit.json`. Source: the private upstream repository pull request a private upstream change at c7d37600 (itsties), fetched
read-only into the isolated clone; its X100T 1.11 overlay compared with the X100T firmware and with our
`overlay/x100t-111.local.json`.

## Method

For every `ui_input_set_*` setter the upstream X100T overlay binds, the audit takes the setter's X70 1.10 trace
string (the `eMode…` name the X70 routine logs). It then finds every X100T 1.11 function that references the same
string. A binding is verified when exactly one X100T function references the string and it is the upstream address.

## Results

- 84 setters are bound upstream; 76 of them are new in a private upstream change (the "76 corrected bindings"), and
  8 existed before.
- All 84 upstream addresses are verified: each trace string has exactly one X100T 1.11 referencing function,
  and it is the upstream address.
- Our overlay overrides 11 setters. All 11 agree with a private upstream change. These are the 11 that M40's
  `reports/input-setter-corrections.json` marked "wrong" in the stock facts; M40 corrected them, and a private upstream change reached the
  same addresses independently.
- The X100T mod calls no setter by address. No mod code, hook or plan changes.

## Table

| Setter | X70 1.10 | X100T (a private upstream change) | New in a private upstream change | Trace string | Unique by trace | Ours (overlay) | M40 fact |
|---|---|---|---|---|---|---|---|
| ui_input_set_adv_dis | 0x8feab4 | 0x90396c | yes | eModeAdvDis | yes | — | — |
| ui_input_set_adv_filter | 0x8ff17c | 0x904034 | yes | eModeAdvFilter | yes | — | — |
| ui_input_set_ae_af_lock | 0x8fd808 | 0x902610 | yes | eModeAeAfLock | yes | 0x902610 (agrees) | wrong |
| ui_input_set_ae_af_lock_status | 0x8fd798 | 0x9025a0 | yes | eAeAfLockStatus | yes | 0x9025a0 (agrees) | wrong |
| ui_input_set_ae_area_linkage_af_area | 0x8fb788 | 0x900728 | yes | eAeAreaLinkageAfArea | yes | — | — |
| ui_input_set_af_assist_led_mode | 0x8fdba4 | 0x9029ac | yes | eAfAssistLedMode | yes | 0x9029ac (agrees) | wrong |
| ui_input_set_aspect | 0x8fbe18 | 0x900db8 | yes | eAspect | yes | 0x900db8 (agrees) | wrong |
| ui_input_set_auto_face_regist | 0x8fdf24 | 0x902d2c | yes | eModeAutoFaceRegist | yes | — | — |
| ui_input_set_before_rec_num | 0x8feea4 | 0x903d5c | yes | eModeBeforeRecNum | yes | — | — |
| ui_input_set_blurring_correct | 0x8fe074 | 0x902e7c | yes | eModeBlurringCorrect | yes | — | — |
| ui_input_set_bracket_mode | 0x8fc198 | 0x901138 | yes | eBracketMode | yes | — | — |
| ui_input_set_built_in_flash_pop_status | 0x8fb638 | 0x9005d8 | yes | eFlashPopStatus | yes | — | — |
| ui_input_set_caf_ctrl_flag | 0x8fd0d8 | 0x901f98 | yes | eCafCtrlFlag | yes | — | — |
| ui_input_set_camera_flash_com | 0x8fb6a8 | 0x900648 | yes | eFlashCom | yes | — | — |
| ui_input_set_camera_flash_mode | 0x8fb5c8 | 0x900568 | yes | eFlashMode | yes | 0x900568 (agrees) | wrong |
| ui_input_set_ccd_raw | 0x8fbef8 | 0x900e98 | yes | eCcdRaw | yes | 0x900e98 (agrees) | wrong |
| ui_input_set_color | 0x8fc588 | 0x9014b8 | yes | eColor | yes | — | — |
| ui_input_set_color_space | 0x8fec74 | 0x903b2c | yes | eModeColorSpace | yes | — | — |
| ui_input_set_cont_mode | 0x8fb404 | 0x9003a8 | yes | eContMode | yes | 0x9003a8 (agrees) | wrong |
| ui_input_set_cont_num | 0x8fee34 | 0x903cec | yes | eModeContNum | yes | — | — |
| ui_input_set_contrast | 0x8fc3c8 | 0x9012f8 | yes | eContrast | yes | — | — |
| ui_input_set_date_print | 0x8fc748 | 0x901678 | yes | eDatePrint | yes | — | — |
| ui_input_set_date_print_order | 0x8fc908 | 0x901838 | yes | eDatePrintOrder | yes | — | — |
| ui_input_set_disp_mode | 0x8fd308 | 0x9021c8 | yes | eDispMode | yes | 0x9021c8 (agrees) | wrong |
| ui_input_set_drange | 0x8fe504 | 0x9033bc | no | eModeDRange | yes | — | — |
| ui_input_set_ea_pixel | 0x8fbb08 | 0x900aa8 | yes | eaPixel | yes | — | — |
| ui_input_set_ea_pixel_movie | 0x8fbb78 | 0x900b18 | yes | eaPixel(Movie) | yes | — | — |
| ui_input_set_ele_zoom | 0x8fdcf4 | 0x902afc | yes | eEleZoom | yes | — | — |
| ui_input_set_enhanced_mod | 0x8fe2a4 | 0x9030ac | yes | eModeEnhancedMod | yes | — | — |
| ui_input_set_exposure | 0x8fc978 | 0x9018a8 | yes | eExposure | yes | — | — |
| ui_input_set_face_detect_side | 0x8fe314 | 0x90311c | yes | eModeFaceDetectSide | yes | — | — |
| ui_input_set_face_recog | 0x8fdeb4 | 0x902cbc | yes | eModeFaceRecog | yes | — | — |
| ui_input_set_focus_mode | 0x8fb8d8 | 0x900878 | yes | eFocusMode | yes | 0x900878 (agrees) | wrong |
| ui_input_set_fsim | 0x8fe3f4 | 0x9031fc | no | eModeFsim | yes | — | — |
| ui_input_set_gpslog | 0x8fc668 | 0x901598 | yes | eModeGPSLog | yes | — | — |
| ui_input_set_gpspos_print | 0x8fc6d8 | 0x901608 | yes | eModeGPSPosPrint | yes | — | — |
| ui_input_set_gpsset | 0x8fc5f8 | 0x901528 | yes | eModeGPSSet | yes | — | — |
| ui_input_set_histogram_data | 0x8fd3e8 | 0x9022a8 | yes | eHistogramData | yes | — | — |
| ui_input_set_iso | 0x8fc438 | 0x901368 | no | eISO | yes | 0x901368 (agrees) | wrong |
| ui_input_set_iso_bracket | 0x8fef14 | 0x903dcc | yes | eModeIsoBracket | yes | — | — |
| ui_input_set_isolimit | 0x8fc4a8 | 0x9013d8 | yes | eISOLimit | yes | — | — |
| ui_input_set_jpeg_inner_jpeg | 0x8fe384 | 0x90318c | yes | eModeJpegInnerJpeg | yes | — | — |
| ui_input_set_lcd_brightness | 0x8fe814 | 0x9036cc | yes | eLcdBrightness | yes | — | — |
| ui_input_set_lcd_gain_mode | 0x8fd728 | 0x902530 | yes | eLcdGainMode | yes | — | — |
| ui_input_set_lens_barrier | 0x8fda54 | 0x90285c | yes | eLensBarrier | yes | — | — |
| ui_input_set_lens_blurring_kind | 0x8ff4d4 | 0x90438c | yes | eModeLensBlurringKind | yes | — | — |
| ui_input_set_lens_conv_setting | 0x8fc208 | 0x9011a8 | yes | eLensConvSetting | yes | — | — |
| ui_input_set_live_view | 0x8fd5a4 | 0x902464 | yes | eModeLiveView | yes | — | — |
| ui_input_set_manner_mode | 0x8fb4e8 | 0x900488 | yes | eMannerMode | yes | — | — |
| ui_input_set_media_write | 0x8ff60c | 0x9044c4 | yes | eModeMediaWrite | yes | — | — |
| ui_input_set_menu_display_mode | 0x8fd148 | 0x902008 | yes | eMenuDisplayMode | yes | — | — |
| ui_input_set_mf_assist_peaking_color | 0x8fc898 | 0x9017c8 | yes | eModeMfAssistPeakingColor | yes | — | — |
| ui_input_set_move_detect | 0x8fe0e4 | 0x902eec | yes | eModeMoveDetect | yes | — | — |
| ui_input_set_movie_drv_still_e_aspect | 0x8fbe88 | 0x900e28 | yes | tMovieDrvStill.eAspect | yes | — | — |
| ui_input_set_movie_drv_still_e_pixel | 0x8fbcc8 | 0x900c68 | yes | tMovieDrvStill.ePixel | yes | — | — |
| ui_input_set_movie_fps | 0x8fbda8 | 0x900d48 | yes | eMovieFps | yes | — | — |
| ui_input_set_ovf_eco_power | 0x8ff254 | 0x90410c | yes | eOvfEcoPower | yes | — | — |
| ui_input_set_photometry | 0x8fb718 | 0x9006b8 | no | ePhotometry | yes | — | — |
| ui_input_set_pre_afmode | 0x8fb948 | 0x9008e8 | yes | ePreAFMode | yes | — | — |
| ui_input_set_quality | 0x8fbd38 | 0x900cd8 | yes | eQuality | yes | — | — |
| ui_input_set_rec_fps | 0x8fedc4 | 0x903c7c | yes | eModeRecFps | yes | — | — |
| ui_input_set_rec_hight_light | 0x8feb94 | 0x903a4c | no | eModeRecHightLight | yes | — | — |
| ui_input_set_rec_nd_filter | 0x8fc278 | 0x901218 | yes | eModeRecNdFilter | yes | — | — |
| ui_input_set_rec_shadow | 0x8fec04 | 0x903abc | no | eModeRecShadow | yes | — | — |
| ui_input_set_red_eye_correct | 0x8fdd64 | 0x902b6c | yes | eModeRedEyeCorrect | yes | — | — |
| ui_input_set_release_focus_priority_caf | 0x8fba98 | 0x900a38 | yes | eReleaseFocusPriorityCaf | yes | — | — |
| ui_input_set_saturation | 0x8fc358 | 0x901288 | yes | eSaturation | yes | — | — |
| ui_input_set_sharpness | 0x8fbfd8 | 0x900f78 | yes | eSharpness | yes | — | — |
| ui_input_set_shutter_sound_mode | 0x8fdb34 | 0x90293c | yes | eShutterSoundMode | yes | — | — |
| ui_input_set_shutter_volume_mode | 0x8fdac4 | 0x9028cc | yes | eShutterVolumeMode | yes | — | — |
| ui_input_set_slow_shutter_speed_limit | 0x8fc518 | 0x901448 | yes | eSlowShutterSpeedLimit | yes | — | — |
| ui_input_set_srauto | 0x8fbc58 | 0x900bf8 | yes | eModeSRAuto | yes | — | — |
| ui_input_set_stop_lcd_back_light | 0x8fe884 | 0x90373c | yes | eStopLcdBackLight | yes | — | — |
| ui_input_set_super_resolution_zoom | 0x8fc048 | 0x900fe8 | no | eSuperResolutionZoom | yes | — | — |
| ui_input_set_super_resolution_zoom_step | 0x8fc0b8 | 0x901058 | no | eSuperResolutionZoomStep | yes | — | — |
| ui_input_set_synthesized_red_eye_save | 0x8fddd4 | 0x902bdc | yes | eSynthesizedRedEyeSave | yes | — | — |
| ui_input_set_through_exp_prev | 0x8fb9b8 | 0x900958 | yes | eModeThroughExpPrev | yes | — | — |
| ui_input_set_turning_angle | 0x8feb24 | 0x9039dc | yes | eModeTurningAngle | yes | — | — |
| ui_input_set_turning_direction | 0x8fe9d4 | 0x90388c | yes | eModeTurningDirection | yes | — | — |
| ui_input_set_ui_disp_face_detect_mode | 0x8fcb38 | 0x901a68 | yes | eUiDispFaceDetectMode | yes | 0x901a68 (agrees) | wrong |
| ui_input_set_water_proof | 0x8ff10c | 0x903fc4 | yes | eModeWaterProof | yes | — | — |
| ui_input_set_wb_bracket | 0x8fef84 | 0x903e3c | yes | eModeWbBracket | yes | — | — |
| ui_input_set_white_balance | 0x8fb7f8 | 0x900798 | yes | eWhiteBalance | yes | — | — |
| ui_input_set_zoom_pos_mem | 0x8fdc84 | 0x902a8c | yes | eZoomPosMem | yes | — | — |

## Defects corrected

None in our sources: the 11 overrides were already correct. Upstream's 76 new bindings name setters our overlay does not override, and the mod calls none of them.
They are recorded as verified facts. They are not adopted into the build, because no X100T feature reaches them.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
