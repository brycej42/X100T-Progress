# X100T_M19_CALLGRAPH_AND_SCC — X100T milestone 19

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

Call graph built from bl targets; SCCs identified. M19 does NOT iterate memory summaries over SCCs (designed, not built at scale); a recursive SCC yields a TOP summary (sound). Indirect calls (bx/blx reg) resolve no target set -> havoc. Tail calls and interworking edges are handled conservatively. This is the honest bounded scope; the SCC memory-summary fixpoint is OFFLINE-REMAINING.
