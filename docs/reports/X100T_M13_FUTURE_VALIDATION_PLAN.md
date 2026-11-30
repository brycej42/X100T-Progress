# X100T milestone 13: future phased validation plan

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. **Planning only. No physical step is authorized now.** This plan describes the evidence each future phase would require; it does not permit testing or flashing, and it presents no nonpersistent method as ready.

Each phase lists required evidence, preconditions, failure modes, independent-review need, abort conditions, and why an earlier phase must succeed first. A later phase never starts until the earlier one has passed with independent review. Nothing here authorizes a camera run; every phase begins with a separate, explicit owner authorization.

## Phase 0 — static close-out (safe now)

- Evidence: trace BSS clearing and the allocator; trace overlay load/unload; trace NAND DMA descriptors to a destination range; map version/calibration stores. All offline.
- Precondition: this milestone's reports.
- Abort: none (read-only).
- Why first: narrows the UNKNOWNs that gate every later phase without touching hardware.

## Phase 1 — independent boot ROM verification

- Required evidence: a read-only X100T boot ROM capture (e.g. an FF80 CPU-visible read on an owner's camera, as done for the X70), with hash; the boot-source strap; the entry CPU state.
- Preconditions: Phase 0; an owner with an X100T; a reviewed FF80 read procedure with a verified service exit.
- Failure modes: FF80 session cannot be opened; debug gate cannot be restored; read is not a true ROM extent.
- Independent review: the capture method and the exit procedure before any session.
- Abort: any sign the service exit is unproven; any persistent write.
- Why first among hardware phases: without the ROM, rows 2/10 of the safety case stay BLOCKED and no execution handoff can be modeled.

## Phase 2 — memory architecture verification

- Required evidence: measured MPU/cache state on handoff; real CCSIDR geometry; a DMA-ownership measurement of the candidate range; confirmation that stock sets no XN there on hardware.
- Preconditions: Phase 1 ROM; an emulator model built from the measured ROM that runs stock unmodified.
- Failure modes: the candidate range is a DMA target; MPU marks it XN; cache geometry breaks the known maintenance sequence.
- Independent review: the memory-ownership claim.
- Abort: any DMA write to the candidate range.
- Why after Phase 1: ROM handoff state is an input to the memory map.

## Phase 3 — nonpersistent execution validation (read-only first)

- Required evidence: a traced, emulated X100T ingress (SD or USB) using the measured ROM; a first on-camera test whose only effect is observable and non-persistent (an LED or a USB descriptor), writing no flash; a demonstrated return to stock by cold boot.
- Preconditions: Phases 1–2; a confined fault model (exact byte/range allowlist, no persistent storage or MMIO writes, a verified code-update/cache method, an unchanged cold-boot source).
- Failure modes: ingress does not exist on X100T; interruption leaves the camera unresponsive; cache incoherence runs stale code.
- Independent review: the payload, the fault model, and the recovery argument.
- Abort: any persistent write; any failure to cold-boot back to stock.
- Why after Phase 2: execution needs verified placement and cache handling.

## Phase 4 — stock firmware restoration validation

- Required evidence: a demonstrated path that returns a modified camera to stock (independent of the modification), with readback verification.
- Preconditions: Phases 1–3; an understood update transaction (first mutation, erase/write/verify order, commit, reboot) and a rollback-acceptance model.
- Failure modes: no independent recovery entry survives (F07/F08/F09); torn write; calibration loss.
- Independent review: the restoration path and its independence from the modification.
- Abort: if no recovery entry is independent of the failure set.
- Why after Phase 3: restoration must be proven before any persistent change is contemplated.

## Phase 5 — limited feature validation

- Required evidence: the sixteen-film feature running on hardware via a proven nonpersistent path, with outputs compared to emulator references.
- Preconditions: Phases 1–4 passed and independently reviewed.
- Abort: any deviation from the recovery guarantees.

## Phase 6 — long-duration stability

- Required evidence: extended on-camera stability once a feature is validated and restoration is proven.
- Preconditions: Phase 5.

## Hard gates

- No persistent write before Phase 4 proves restoration.
- No flashing is a first test of any unverified feature.
- Every phase is independently reviewed and separately authorized.
- A single UNKNOWN in a phase's required evidence blocks that phase.
