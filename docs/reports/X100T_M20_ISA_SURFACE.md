# X100T milestone 20: ISA surface (Gate B)

*X100T research and development by Bryce Joles.*

2026-11-12. The actual instruction-state surface, from the firmware bytes. **No camera.** Data: `reports/m20-prov/isa_surface.json`.

## Executable regions (decoder mode A32)

| Role | Virtual range | Bytes | Words |
|---|---|---|---|
| kernel | 0x40000–0x4dba0 | 56,224 | 14,056 |
| kernel | 0xd0000–0xddb80 | 56,192 | 14,048 |
| resident-module | 0x130000–0x4c3a98 | 3,750,552 | 937,638 |
| resident | 0x640000–0x6c0e54 | 527,956 | 131,989 |
| resident | 0x8a0400–0xbde520 | 3,399,968 | 849,992 |
| resident | 0xf52b00–0x1526160 | 6,108,768 | 1,527,192 |

Candidate `[0x4d0000,0x640000)` lies in the GAP between resident-module (ends 0x4c3a98) and resident (starts 0x640000): it is not inside any executable region.

## ARM / Thumb evidence

- **A32: OBSERVED.** All executable regions decode as A32, word-aligned, consistent with M13–M19 and with word-aligned entry points (kernels 0x40000/0xd0000; app 0x9413dc/0x10c1f08).
- **Thumb (T32/T16): NOT OBSERVED.** No Thumb ISA marker in `facts.json` (the sole "thumb" string is the symbol `playback_still_prepare_thumbnail_metadata` — "thumbnail", not Thumb). No independently decoded Thumb entry point.
- **Interworking:** 2,880 BLX-immediate markers appear among A32-decoded words. A genuine BLX-imm switches to Thumb at its target; however, among a corpus that is largely data-as-code these may be misdecoded data. They are NOT used to claim a Thumb region without an independently decoded Thumb entry. Recorded as interworking candidates only.

This is an honest NOT OBSERVED, not a claim of "no Thumb present": a Thumb region reachable only through an unresolved indirect/BX could exist and would be mis-decoded as A32 here. That residual is carried as census uncertainty.

## Extensions

- **VFP/coprocessor memory forms** (op1=0b110 encodings) ARE present in the decode and counted (LDC/STC/VLDR/VSTR). Whether they are genuine code or data-as-code is not separated.
- **Advanced SIMD** is not separately decoded; folded into coprocessor/unknown accounting.
- Extension presence is asserted only from decoded bytes, never from ARMv7-R capability.

## Undecodable / unknown
Executable-corpus undecodable words: 2,258; recognized-but-unknown-memory-semantics: 51,439 (Gate O). No potentially-memory-affecting unknown form is silently dropped.
