# X100T M63: added films in RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: BLOCKED.** The picker's film list is not yet located.

**New in M63:** the mod now loads where RAW CONVERSION works.

## 1. Control with the mod loaded (`m63-c-picker`)

- With FINE+RAW and the mod loaded, RAW CONVERSION opens.
- The film picker shows the stock list. With 11 DOWNs the cursor wraps from PROVIA/STANDARD back to PROVIA/STANDARD (s17, s28), so the picker holds exactly the **11 stock films**; one more gives Velvia/VIVID (s29).
- **No added film appears.** The mod's film rows extend:
  - the shooting, Fn, custom, Q and bracket picker nodes;
  - the conversion slots `0xb58bcc` and `0xb58bd4`–`0xb58bdc`.

  RAW CONVERSION uses none of these.

## 2. Static search (new, read-only)

`reports/m63_tools/conversion_slots.py` → `reports/m63-prov/conversion-slots.json`.

**The slot table at `0xb58580` is indexed by setting id:**
- film `0x193` → `0xb58bcc`;
- brackets `0x195`–`0x197` → `0xb58bd4`–`0xb58bdc`.

**Per-film tables:**
- Many settings carry 14-row per-film tables (rows 0–13, the layout `film_menu.conversion` checks).
- Only the film and bracket tables map film values. Every other table's second column is `0x7ffffffe`.

**Menu nodes:**
- No other menu node shares the shooting, Fn, custom, Q or bracket film children lists (`reports/m63-film-nodes.log`).

**Conclusion:** RAW CONVERSION builds its film list elsewhere. The reported picker step +0x11a and rows 0x2 / 0x6 (a private upstream change) were not verified; their sources are absent and permission is unknown.

## 3. What unblocks it

Locate the list the RAW CONVERSION picker reads. Experimental build 4 offers store watches but no read watch.

**Next step:**
1. Trace the picker's draw with a write watch on its cursor and screen state while pressing DOWN.
2. Then disassemble the reader.
3. Then add our films to that list with the same stock-word checks.
4. Then verify that development uses our film tables. The film adapter is keyed on the film value, which conversion may pass unchanged; this is not verified.

**Not done:**
- conversion-specific effects;
- the per-film photographic comparison;
- RAW CONVERSION WB SHIFT with added films.

**Preserved:**
- stock conversion, verified in M62 and again here with the mod loaded;
- original RAW bytes.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
