# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 4: X100T_M86_UPSTREAM_REVIEW.md's table from the GitHub records in m86-prov/upstream (read-only `gh pr view`,
2026-12-22) and the dispositions below. Every fetched PR needs a row here and every row a record.
    python reports/m86_tools/upstream_review.py      -> m59-experimental/m86/draft/UPSTREAM_REVIEW.md, m86-prov/upstream/review.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)

HERE = PROV / 'upstream'
DRAFT = DEV.parents[2] / 'm59-experimental/m86/draft/UPSTREAM_REVIEW.md'
CLASSES = ('ADOPTED', 'ADAPTED', 'REFERENCE ONLY', 'NOT APPLICABLE', 'DEFERRED')
V, T = 'the private upstream repository', 'openfugaku/openfugaku-tools'
# (repo, number): (class, what it does, depends on, its evidence, X100T: how it applies and what differs here)
ROWS = {
    (V, 3833): ('REFERENCE ONLY', 'The upstream X100T 1.11 mod port: symbols, mods and guides for this body', 'main', 'emulator guides on x100t-111', 'Names and offsets are used to locate stock routines, each checked against this firmware\'s bytes. Its memory layout, spill ranges and mods are not used. See X100T_M86_UPSTREAM_DELTA.md.'),
    (V, 4638): ('ADAPTED', 'Each development carries its own film record, filed by stage', 'none', 'X70/X-E2S emulator guides', 'The principle holds here and is simpler: this body writes a photo\'s MakerNote directly before every encode a pass uses. Own implementation, X100T_PHOTO_RECORD=1.'),
    (V, 4066): ('REFERENCE ONLY', 'X70 bracket face result; custom bracket frames keyed by still run', 'none', 'X70 emulator', 'The emulator face answer is already a runner option here (--face-empty). The run counter is not needed: the stage holds the frame number.'),
    (V, 3368): ('REFERENCE ONLY', 'Stock RAW capture and RAW CONVERSION guides; X100T develop-raw', 'a private upstream change', 'emulator, X100T included', 'Confirmed independently: stock and mod conversions run on builds 10 and 11. The approved runner still needs the decoder fix (B-28).'),
    (V, 4500): ('ADAPTED', 'The photo\'s own film icon in playback for added films', 'lib/films', 'X70, X-E2, X-E2S, X100T guides', 'The idea and the draw point are used; the X100T has four stock icon chains and this mod\'s film codes and icons. X100T_PLAYBACK_ICONS=1.'),
    (V, 3828): ('REFERENCE ONLY', 'Ten-record RAF with the aspect inside RAFData', 'none', 'EXR II emulator', 'This mod already keeps ten RAF records (M81).'),
    (V, 3591): ('REFERENCE ONLY', 'X-E2S viewfinder mask fit and cropped embedded previews', 'none', 'X-E2S guides', 'The EVF mask rule was measured here separately (M85, M86 framing).'),
    (V, 3572): ('REFERENCE ONLY', 'Native REC drawing stopped and landed off; stock display collector', 'none', 'host and X70', 'A warning about replacing stock\'s first frame; this mod does not.'),
    (V, 4446): ('REFERENCE ONLY', 'Movie guides read the stills-restore flag at each body\'s offset', 'a private upstream change', 'X-E2S, X-E2 guides', 'A masked immediate hid a wrong offset. Movie work here must confirm the X100T offset from its own bytes.'),
    (V, 4610): ('DEFERRED', 'A SHOOTING MENU row that opens stock\'s DRIVE menu', 'a private upstream change', 'X70, X-E2 guides', 'Useful as the entry point for CUSTOM SETTINGS BKT; draft upstream.'),
    (V, 4249): ('DEFERRED', 'Per-pixel passes walk only the pixels a cropped shot keeps', 'a private upstream change', 'X-E2S emulator timing', 'A speed gain for cropped ratios; needs the X100T\'s own warp window, not measured.'),
    (V, 4623): ('NOT APPLICABLE', 'MATTE: effects inside the canvas', 'shaped-capture', 'X-T1, X-E2S', 'This mod has no MATTE.'),
    (V, 4608): ('NOT APPLICABLE', 'No Color Chrome table lease when the film table carries the law', 'a private upstream change', 'X-E2S', 'Color Chrome here uses small tables inside the image; no lease.'),
    (V, 4042): ('DEFERRED', 'SMALL and LARGE grain from one 256 x 256 store', 'a private upstream change, a private upstream change', 'three X-E2S camera sittings', 'The 101,696-byte store does not fit the remaining space of the fixed 327,680-byte region.'),
    (V, 4026): ('DEFERRED', 'LARGE grain from the 256 x 256 store', 'none', 'X70, X-E2S', 'Same size limit; see X100T_M86_GRAIN.md.'),
    (V, 4038): ('REFERENCE ONLY', 'ACROS keeps its own white grain beside LARGE', 'a private upstream change', 'X100VI conversions', 'Measurements used for the ACROS question; no code.'),
    (V, 3628): ('REFERENCE ONLY', 'GRAIN AUTO: strength by ISO at the chosen size', 'a private upstream change', 'X-E2S sheets, owner approved', 'The ISO ramp is the host prototype\'s source; X100T noise is not measured.'),
    (V, 4291): ('REFERENCE ONLY', 'L1D timing models preloads', 'tools a private upstream change', 'X-E2S camera comparison', 'Emulator pass times from before it overstate preload gains; none are claimed here.'),
    (V, 3952): ('REFERENCE ONLY', 'Live-view chroma correction for EXR II bodies', 'none', 'X-E2S measurement', 'Not applied, as instructed. It changes live view and movie only, not stills.'),
    (V, 4652): ('ADAPTED', 'Memory soak fails when it cannot read its ledger', 'none', 'host tests, X-E2S and X70 soak', 'The same fault class was found and fixed here: X100T_M86_MEMORY_INSTRUMENTATION.md. No code copied.'),
    (V, 4056): ('REFERENCE ONLY', 'Passes lower their priority so stock\'s dispatcher runs', 'none', 'X70 emulator', 'Upstream wires it on the X70 alone, whose passes run at main_ui\'s priority. X100T passes run on task 27; see X100T_M86_SCHEDULING.md.'),
    (V, 4036): ('REFERENCE ONLY', 'Crash soak guides', 'none', 'X70 emulator', 'The loop shapes are the model for X100T_M86_ENDURANCE.md.'),
    (V, 4569): ('REFERENCE ONLY', 'One task-state read per wait evaluation', 'none', 'host timing', 'This runner reads state once per step.'),
    (V, 4568): ('REFERENCE ONLY', 'One lavapipe thread per walkthrough process', 'none', 'host timing', 'Runner speed only; our runs do not use that harness.'),
    (V, 3914): ('NOT APPLICABLE', 'Lease buffers only while a feature is in use', 'a private upstream change', 'X-E2S, X70', 'Leases upstream spare memory in ranges H and E. This project\'s fixed allocation rules them out.'),
    (V, 3958): ('NOT APPLICABLE', 'Build-time spare-memory plan', 'a private upstream change', 'emulator', 'Same reason; no spare range is verified on the X100T.'),
    (V, 4011): ('NOT APPLICABLE', 'Generators and tables in less space', 'a private upstream change', 'in progress', 'Upstream\'s generators are not used here.'),
    (V, 3906): ('REFERENCE ONLY', 'Measure and guard the primary region', 'none', 'builds', 'This project already checks its image against its region at link time.'),
    (V, 3963): ('ADAPTED', 'X100T: build mods at -Oz', 'a private upstream change', 'x100t-111 build', 'Here -Oz is limited to seven cold files: 303,704 B against 306,428 B. X100T_M86_COMPILER.md.'),
    (V, 3973): ('REFERENCE ONLY', 'Thumb-2 mod code on EXR II', 'a private upstream change', 'emulator, regressions listed', 'Closed unmerged. Thumb-2 for four files has been the default here since M84.'),
    (V, 4482): ('REFERENCE ONLY', 'No whole-cache walks on EXR II', 'a private upstream change', 'X-E2S camera', 'This mod calls stock\'s own clean-and-invalidate entry. Unproven on an X100T.'),
    (V, 4418): ('REFERENCE ONLY', 'Cross-core cache-line ownership', 'none', 'X-E2S camera freeze and fix', 'A real physical risk class: listed as a pre-hardware check in X100T_M86_BLOCKERS.md.'),
    (V, 4503): ('REFERENCE ONLY', 'Send JPEGs larger than stock\'s 12,288,000-byte limit', 'tools a private upstream change', '14 emulator guides, X100T included', 'Its virtual phone client is adapted for the tests. The mod change is not needed: this mod\'s JPEGs cannot exceed 11,985,408 bytes.'),
    (V, 4087): ('DEFERRED', 'Fujimod Sync for EXR II bodies with Wi-Fi', 'a private upstream change', 'X-E2, X-E2S guides', 'Separate from WIRELESS COMMUNICATION and PC AUTO SAVE; needs an app and network code.'),
    (V, 3466): ('REFERENCE ONLY', 'X70 photo sync with Companion', 'none', 'X70 camera', 'As above.'),
    (V, 3867): ('NOT APPLICABLE', 'Card capture guard waits for UI mode changes', 'a private upstream change', 'X70, X-E2, X-E2S', 'Part of upstream\'s card helper, not used here.'),
    (V, 3953): ('NOT APPLICABLE', 'Card records and helper bootstrap', 'a private upstream change', 'emulator', 'As above.'),
    (V, 4624): ('REFERENCE ONLY', 'X-T3/GFX100S custom settings bracket, up to six frames', 'a private upstream change, a private upstream change', 'GFX100S camera', 'Design only. The X100T stock group holds three frames and no reason was found to exceed it.'),
    (T, 1653): ('ADOPTED', 'A virtual phone that joins the camera\'s network', 'none', 'emulator tests', 'In build 12, unchanged.'),
    (T, 1663): ('ADOPTED', 'X100T saved profile with a network name', 'none', 'X100T emulator', 'In build 12, unchanged; still open upstream. It resolves B-24.'),
    (T, 1614): ('REFERENCE ONLY', 'Test: phase interrupts are not RAW delivery', 'none', 'unit test', 'Test only.'),
    (T, 1579): ('DEFERRED', 'Preload linefills in the L1D model', 'a private upstream change', 'X-E2S camera', 'After build 12\'s base; only matters with cache timing on.'),
    (T, 1561): ('DEFERRED', 'X-E2S RAW readout follows sensor lines', 'none', 'X-E2S camera', 'After build 12\'s base; X-E2S timing.'),
    (T, 1544): ('ADOPTED', 'Timer ignores a zero write while running', 'none', 'X-T1 camera', 'Base of builds 11 and 12.'),
    (T, 1531): ('ADOPTED', 'L1D cost in virtual time (off by default)', 'none', 'unit tests', 'In builds 11 and 12, left off.'),
    (T, 1530): ('ADOPTED', 'A new raster runs at its own length', 'none', 'X100T bracket failure', 'In builds 11 and 12.'),
    (T, 1507): ('ADOPTED', 'X100T movie audio duplex', 'none', 'X100T movie start', 'In builds 11 and 12. X100T_M86_MOVIE.md.'),
}


def main():
    records = {}
    for path in HERE.glob('*-[0-9]*.json'):
        repo, _, number = path.stem.rpartition('-')
        if repo in ('justjake_the private upstream repository', 'openfugaku_openfugaku-tools'):
            records[(V if repo.startswith('justjake') else T, int(number))] = json.loads(path.read_text(encoding='utf-8'))
    if set(records) != set(ROWS):
        raise SystemExit(f'records and rows differ: {set(records) ^ set(ROWS)}')
    bad = {k: r[0] for k, r in ROWS.items() if r[0] not in CLASSES}
    if bad:
        raise SystemExit(bad)
    out, body = [], []
    for repo in (T, V):
        body.append(f'\n## {repo}\n\n| PR | Status | Head / merge | Author | Files | Purpose | Depends on | Upstream evidence | X100T: applicability and differences | Disposition |\n|---|---|---|---|---:|---|---|---|---|---|')
        for (r, number), (kind, purpose, depends, tests, local) in sorted(ROWS.items(), key=lambda i: i[0][1]):
            if r != repo:
                continue
            d = records[(r, number)]
            state = 'merged ' + d['mergedAt'][:10] if d['mergedAt'] else d['state'].lower() + (', draft' if d['isDraft'] else '')
            merge = (d['mergeCommit'] or {}).get('oid', '')[:10] or '—'
            files = f"{len(d['files'])}{'+' if len(d['files']) == 100 else ''}"
            out.append(dict(repo=r, number=number, state=state, head=d['headRefOid'], merge=merge, author=d['author']['login'], files=files, purpose=purpose, disposition=kind, x100t=local))
            body.append(f"| [#{number}](https://github.com/{r}/pull/{number}) | {state} | {d['headRefOid'][:10]} / {merge} | {d['author']['login']} | {files} | {purpose} | {depends} | {tests} | {local} | **{kind}** |")
    counts = {k: sum(o['disposition'] == k for o in out) for k in CLASSES}
    (HERE / 'review.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    DRAFT.write_bytes(('''# X100T M86 — Upstream review

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. **Read-only.** Every record was fetched through the GitHub API and is saved in `reports/m86-prov/upstream/`. Nothing
was posted, commented or contacted. "Files" stops at 100, where the API's list does.

Main heads when read: openfugaku/openfugaku-tools `89faf62994` (146 commits after build 11's base `20f74bcc`),
the private upstream repository `6906bcb6d8`, itsties/X100T-Progress `f9f6bd117f` (unchanged since M78; no pull requests).

''' + 'Dispositions: ' + ', '.join(f'{v} {k}' for k, v in counts.items()) + f' ({len(out)} pull requests).\n\n'
        + '**ADOPTED** means upstream code runs in this project\'s emulator builds. **ADAPTED** means an idea was reimplemented here with '
        + 'credit. No upstream mod code is copied into the X100T image by M86.\n' + '\n'.join(body)
        + '''

## What must not be assumed from another body

* The 0xeddc stills-restore flag, main_ui's priority relation, spare-memory ranges H and E, the X-E2S grain and timing
  calibration, and the X70's stage word 0 as the film: each is wrong or unproven on the X100T.
* Upstream's three capabilities stay separate here: the emulator's virtual phone, Fujimod Sync, and stock PC AUTO SAVE.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
''').encode())
    print(counts, len(out))


if __name__ == '__main__':
    main()
