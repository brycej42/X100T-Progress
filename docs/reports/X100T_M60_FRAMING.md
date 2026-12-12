# X100T M60: stock framing guides

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **Status: not exercised; blocked.** No option was added, and FRAMING GUIDELINE and ASPECT RATIO stay NOT IMPLEMENTED. Aspect-ratio and noise-reduction work stays deferred while a private upstream change is open.

## 1. Experimental emulator (M60 build 3)

- Live view works: REC shows metered P, 1/250 s, f/5.6, ISO 200 and the stock OSD on the panel (`m60/qual/s1/s01.png`).
- GRID 9, GRID 24 and HD FRAMING are chosen under SET-UP 2 > SCREEN SET-UP > FRAMING GUIDELINE (M59 §1). The guide is displayed in the DISP/BACK display mode that shows it.
- Both MENU/OK and DISP/BACK are ADC resistor-ladder keys. The experimental emulator refuses them: `ADC calibration bytes are unavailable` (`X100T_M60_EMULATOR_REPAIR.md` §5.1).
- So a guide can be neither selected nor displayed there. No guide appears in the default REC display.
- Writing setting 0xe2 directly would bypass the stock menu, so it was not done. It would also not be native input, and it would not establish the display condition.

## 2. Approved emulator

M59's result stands: choosing a guide is established, but stock REC never read setting 0xe2 or ran the resolved grid routines in any captured display mode (`X100T_M59_FRAMING_FOUNDATIONS.md` §2). M60 added no new investigation there, so known work was not repeated.

## 3. What would unblock it

- Experimental: X100T factory configuration data for the ADC key thresholds, or an upstream X100T control path that does not need it.
- Then:
  - select each of the three guides through the native picker;
  - cycle DISP/BACK;
  - capture the panel;
  - record which display mode draws each guide and whether it clears.
- Approved: settings 0xde/0xdf and the second (EVF) output, as M59 listed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
