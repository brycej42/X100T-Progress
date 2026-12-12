# X100T M64: added films in RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. **Status: BLOCKED (narrowed).** Classification: **not implemented**. The RAW CONVERSION picker does not read any stored film list; its list is built at run time. No placeholder was added.

## 1. Upstream references

- The references named for this track (`01fc8f35c5`, `2cdfef9a01`, `96898af6ca`, and `fb4c915358` for WB SHIFT) are absent from every local checkout:
  - Jake's private upstream repository;
  - its `fujimod/`;
  - `repos/fffw`;
  - `Fuji-X100T/upstream/fujimod`;
  - `m59-experimental/m60-ref`.
- Lazy fetch stays disabled (`GIT_NO_LAZY_FETCH=1`) and nothing was fetched: no external communication. The reported picker step at X100T `+0x11a` and rows 0x2 and 0x6 therefore remain unverified.

## 2. New static evidence (read only)

**Method:** searched every resident unit of X100T 1.11 (`stock_image.load('x100t-111')`, six regions) for the picker's 11 films in their on-screen order (PROVIA, Velvia, ASTIA, CLASSIC CHROME, PRO Neg. Hi, PRO Neg. Std, MONOCHROME, +Ye, +R, +G, SEPIA = 0, 3, 1, 13, 12, 11, 7, 9, 8, 10, 5). This is the shooting picker's order; M63 saw the RAW CONVERSION picker start PROVIA, Velvia. Output: `reports/m64-prov/raw-list-search.txt`.

| Form searched | Hits |
|---|---|
| Contiguous u8, u16, u32 | none |
| u32 at strides 8–24 | 6, all stride 8 |
| u8 and u16 at strides 2–48 | the same 6 (stride 8) |
| Inverse map, value → position (u8, u16, u32; 2, 4, 6 free) | none |

**The six stride-8 lists are menu children tables (key, record), each terminated by `0x7ffffffe`.** Each one's referencing word identifies a known node (children at node + 0x20):

| List | Node | Picker | Extended by the mod |
|---|---|---|---|
| `0xa86f80` | `0xa8d094`, `0xa8675c` | shooting menu, Fn (shared) | yes |
| `0xa8687c` | `0xa904ec` | custom | yes |
| `0xa8d034` | `0xaa5698` | Q | yes |
| `0xaa36c0` | `0xa9d62c` | bracket 1 (`0x195`) | yes |
| `0xa9d594` | `0xa9e054` | bracket 2 (`0x196`) | yes |
| `0xaa3960` | `0xaa27f4` | bracket 3 (`0x197`) | yes |

**Conclusion:** no other stored copy of the film list exists, in any of these layouts. M63 showed the RAW CONVERSION picker still holds exactly 11 films with the mod loaded, after all six lists were replaced. So the picker builds its 11 rows at run time: from code constants or a loop, or from a copy taken before the mod's install.

## 3. What unblocks it

1. In the experimental emulator (the only place RAW CONVERSION runs), open the picker and search guest RAM for an 11-entry list. If one is found, watch its writes back to the routine that fills it.
2. If none exists, trace the picker's draw while pressing DOWN (M63 next step 1) to the routine that maps a row to a film value.
3. Only then can a hook add rows, with stock-word checks as for the other pickers. Development with our film tables (keyed on the film value) then needs its own verification.

This needs the experimental runner with a RAM search step, beyond M64's bounded tracing.

## 4. Unchanged

- Stock RAW CONVERSION (M62, M63) and the original RAW bytes are unchanged.
- The mod changes nothing in conversion.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
