# X100T_M19_ALIAS_AND_POINTS_TO — X100T milestone 19

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

Points-to: object+offset is tracked only for immutable-firmware reads (exact object + interval offset). Mutable loads -> TOP (no may-points-to set, because an unknown writer may exist). No alias group is assumed; the bit-30 transform yields an ALIAS_TRANSFORMED_POINTER kept distinct from a physical object (physical identity UNKNOWN). No points-to target is dropped to save runtime - a mutable load is the full unknown set (TOP), never a truncated finite set.
