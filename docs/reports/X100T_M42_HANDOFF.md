# X100T M42 handoff: emulator reliability and film-processing foundation (2026-11-28)

## Results

1. **Baseline:**
   - `m41-end` 573/573;
   - 2,217 passed, 0 failed, 0 skipped;
   - fork `bd5b709e…` verified;
   - firmware, both FujiMod trees and Jake's checkout (HEAD `<private rev>`, 20 modified, 0 untracked) unchanged.

   One input changed during the baseline run: my own new `reports/m42_tools/av_history.py`, written while the run was in progress (`reports/m42-prov/baseline/freeze-compare.txt`).
2. **The recurring access violations are explained:**
   - Each is Unicorn's on-demand commit of its translated-code buffer: a write into reserved `PAGE_EXECUTE_READWRITE` memory, which Unicorn's vectored handler commits in 4 MiB steps before resuming.
   - Python's faulthandler, enabled by pytest, prints each one first.
   - Counts are 78–79 in every saved full regression since M32. They do not affect test results (`X100T_M42_NATIVE_EXCEPTIONS.md`).
3. **The shutdown crash is the same mechanism at the end of the buffer.** Unicorn's handler asks for 4 MiB even inside the last 4 MiB of the 128 MiB cache, so `VirtualAlloc` fails and the process dies.
   - Recorded at fault time: commit 36 at offset `0x7c07000`, request past the end.
   - The control stays at or below `0x7404000` and completes.
   - It is not a firmware, mod or emulated-hardware defect.
4. **Fixed locally:** `src/x100t_dev/code_buffer_commit.py`, installed by `import x100t_dev`, commits to the allocation end in exactly that case. The reproducer now completes its stock power-off (exit 0, supply off at second 106). The protected trees are unchanged.
5. **Film brackets:** no correction needed. Our installer and tests already use the three-slot, per-mode layout.
6. **Compatibility tables:**
   - 1 row × 12 columns, 2 header columns, 3 inputs (from the reader's instructions);
   - one rule: inputs (4, 6) turn every keyed film into PROVIA;
   - our installer extends added films consistently; card films are untouched.

   The rule's inputs are not identified. **Correction 81:** the rules are 48 bytes, not M41's 0x68.
7. **Image output:**
   - Added films change decoded pixels against PROVIA (ETERNA 17.2, CLASSIC Neg. 15.0, ACROS 48.1), and repeat exactly.
   - No controlled stock-film pair exists in the recorded runs.
   - Every recorded capture is L 3:2, 4896 × 3264, sRGB (`X100T_M42_IMAGE_PIPELINE.md`).
8. **Regression at close:** 2,238 passed, 0 failed, 0 skipped, exit 0, 465.13 s, run alone on the verified fork with the fix active (`reports/m42-prov/final/`); 0 input mutations of 2,694. Separately: 78 handled code-buffer commit notices; the fix acted 0 times. Integrity checks pass (`integrity.json`).

## Corrections

81. M41's fact package recorded the X100T compatibility rules as 0x68 bytes, the X70 size. The reader passes 1 row × 12 columns, so the table is 48 bytes (`reports/m42-prov/compatibility.json`).
82. M38–M40 described the shutdown crash as "mod-specific" with an unexplained cause. It is a host emulator defect: Unicorn's code-buffer commit at the end of its reservation. The mod's workload only determines when the cache fills.
83. M41 called the faulthandler notices "exceptions the native module handles". That was right for 78–79 of them per regression. The shutdown crash is the one case Unicorn does not handle.
84. My first draft of the image report paired Velvia against a PROVIA reference that was itself Velvia. It was corrected before sealing: there is no controlled stock-film pair.

## Blocked or open

- The other plane sizes: needs an IMAGE SIZE drive in the emulator runs.
- The compatibility rule's two inputs.
- The `visible` crash variant was not rerun with the fix.
- `uncached_alias` stays inferred.
- F14 UNKNOWN; movie and Wi-Fi NOT-EXERCISED; the candidate region unverified.

## Next (M43): the highest-value implementation task

Add IMAGE SIZE and aspect drives, and measure the still plane at M, S, 16:9 and 1:1. Then wire the verified ARM grain pass to a native menu setting with persistence, sized from the measured planes.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
