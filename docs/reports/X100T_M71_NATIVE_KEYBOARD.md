# X100T M71 — native text-entry controller

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. **Status: BLOCKED (unchanged from M62).** No controller was built. Recipe naming was therefore not started.
No Focalized UI.

## M71 evidence

* M62's contract stands:
  * init 0x107c714 and dispatch 0x107b2c4 take no arguments;
  * the text is read from and stored to stock settings 0xb0 (string) and 0xb1 (length);
  * every caller lies inside the wireless/text app 0xfe4000–0xfe9000.
* M71 searched the stock image for any direct reference (literal word or movw/movt pair) to the field buffers 0xcbc608
  and 0xcbc62e, and to the cursor byte 0xcbc568. There are **none**. The buffers are reached as base +
  offset from 0xca00b8, so the owning screen cannot be found by address search.

## Acceptance list (for when a host exists)

Each check has to pass in the emulator through native input:
* cursor movement;
* insert and delete;
* prefill;
* length bounds;
* SET and BACK;
* the parent menu restored;
* repeated invocation;
* no side effects on settings 0xb0/0xb1 or any other stock field.

Recipe text is never stored temporarily in an unrelated stock field.

## Next evidence

A RAM write watch (MWW) on 0xcbc608–0xcbc660 during M61's WIRELESS NAME and EDIT FILE NAME routes, to find the pc
that fills the fields, and from it the screen that owns them.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
