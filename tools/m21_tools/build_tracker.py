# SPDX-License-Identifier: GPL-2.0-or-later
"""M21 Gate 9: build the versioned FujiMod tracker database.

Legacy 71-item snapshot = verbatim from the M21 audit document (user-reported X70 tracker).
Current snapshot = verifiable local mod set (decomp/mods/fujimod.json) + audit-reported upstream counts
(clearly labeled reported vs verified; no fabricated verbatim rows). Offline only. No camera.
"""
import json
from pathlib import Path
from collections import Counter

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'


def row(rid, text, appl, status, ev, test):
    return dict(id=rid, source_text=text, x100t_applicable=appl, x100t_status=status,
                evidence=ev, required_test=test, physical_required=status.startswith('BLOCKED'))


def build():
    S = []
    static_items = [
        ('Update file registered, unpacked and its corpus exported', 'X100T-specific corpus/provenance'),
        ('Function index built and facts located', 'X100T index + fact provenance'),
        ('Catalog firmware record published', 'X100T catalog record'),
        ('Service-mode entry, debug gate and FF80 memory access located', 'Static X100T evidence only; no physical invocation'),
        ('Bulk read source located', 'Static X100T control/data-flow evidence'),
        ('Flash reader located', 'Static X100T evidence'),
        ('State-dump regions located', 'X100T region provenance'),
        ('USB restart request located', 'Static X100T call-path evidence'),
        ('Physical controls mapped to firmware inputs', 'X100T-specific mapping'),
        ('Settings layout located', 'X100T layout + validation'),
        ('SD-boot load map and packaging located', 'Static/emulator evidence only'),
    ]
    for i, (t, te) in enumerate(static_items, 1):
        S.append(row('S%02d' % i, t, 'TBD', 'UNKNOWN', '', te))
    S.append(row('S12', 'Boot ROM X70 dump', 'Not transferable as evidence', 'N/A',
                 'X70 ROM 4ecedfbf is X70 EXR II only (M13); cannot satisfy X100T', 'X70 ROM cannot satisfy X100T requirement'))

    E = []
    emu_items = [
        ('Boot', 'Stock X100T emulator boot acceptance'), ('Record picture', 'Deterministic emulator capture'),
        ('Record movie', 'Emulator movie workflow'), ('Control input', 'Input-state acceptance'),
        ('Control layout', 'X100T control mapping'), ('Menus', 'Navigation/render regression'),
        ('Focus', 'Emulator focus behavior'), ('Lens', 'X100T fixed-lens emulation evidence'),
        ('Film simulations', 'Per-simulation state/output tests'), ('Playback picture', 'Emulator playback'),
        ('Playback movie', 'Emulator movie playback'), ('Develop RAW', 'RAW-development workflow'),
        ('SD', 'SD-model functional tests'),
    ]
    for i, (t, te) in enumerate(emu_items, 1):
        E.append(row('E%02d' % i, t, 'Yes', 'UNKNOWN', '', te))
    E.append(row('E14', 'Our SD card of the stock firmware boots', 'Yes', 'BLOCKED_PHYSICAL', '',
                 'Emulator result cannot satisfy camera row'))
    E.append(row('E15', 'The stock updater installs an update from the card', 'Yes', 'BLOCKED_PHYSICAL',
                 'erase 0x94c958/program 0x94cb28 located (M15), verify/commit UNKNOWN',
                 'Faithful updater emulator required before any physical consideration'))

    C = []
    cam_items = [
        ('Identified over FF80 in service mode', 'Separate future authorization only'),
        ('Debug read gate enabled in RAM', 'Separate future authorization only'),
        ('Uploaded code runs in RAM and is cleaned up', 'Prohibited under present boundary'),
        ('Bulk reads at 1 MiB/s or more', 'Physical measurement required'),
        ('Internal flash backed up', 'Physical operation required'),
        ('Camera state dumped (RAM at least)', 'Physical operation required'),
        ('Debug mode saved persistently', 'Persistent physical change prohibited'),
        ('FF80 answers in normal mode', 'Physical operation required'),
        ('Restarts itself on a USB request', 'Physical operation required'),
        ('Menus driven over FF80', 'Physical operation required'),
        ('FujiMod runs from RAM', 'Explicitly prohibited now'),
    ]
    for i, (t, te) in enumerate(cam_items, 1):
        C.append(row('C%02d' % i, t, 'Possibly', 'BLOCKED_PHYSICAL', '', te))

    feat = [
        ('F01', 'af', 'TBD', 'NOT_IMPLEMENTED', ''), ('F02', 'fujimod', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F03', 'aspect-ratio', 'Yes', 'NOT_IMPLEMENTED', ''), ('F04', 'surround-view', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F05', 'desqueeze', 'TBD', 'NOT_IMPLEMENTED', ''), ('F06', 'desqueeze-jpeg', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F07', 'jpeg-max', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F08', 'noise-reduction', 'Yes', 'NOT_IMPLEMENTED', 'NR registers FFF44010/14 located; emulator does not model NR pixels'),
        ('F09', 'framing-guideline', 'Yes', 'NOT_IMPLEMENTED', ''),
        ('F10', 'film-sims', 'Yes', 'EMULATOR_ONLY', '11 stock films swept; 6 added films render (X100T_FILM_*)'),
        ('F11', 'card-films', 'Yes', 'EMULATOR_ONLY', '16 card films default, full lifecycle (X100T_FILM_CARDS)'),
        ('F12', 'film-editor', 'Yes', 'NOT_IMPLEMENTED', 'blocked on lib/menu port + verified region (X100T_FILM_EDITOR_*)'),
        ('F13', 'highlight-meter', 'TBD', 'NOT_IMPLEMENTED', ''), ('F14', 'raw-view', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F15', 'f-log', 'TBD', 'NOT_IMPLEMENTED', ''), ('F16', 'raw-exposure', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F17', 'hdmi-rec', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F18', 'controls', 'Yes', 'NOT_IMPLEMENTED', 'continuous flag ui_input_settings+0x0c located'),
        ('F19', 'menu-theme', 'Yes', 'NOT_IMPLEMENTED', ''), ('F20', 'overlay-opacity', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F21', 'menu-tap', 'Hardware applicability TBD', 'NOT_IMPLEMENTED', ''),
        ('F22', 'recipes', 'Yes', 'EMULATOR_ONLY', 'recipes cover tone/DR/WB, persistence (X100T_CUSTOM_SETTINGS)'),
        ('F23', 'snap-focus', 'Yes', 'NOT_IMPLEMENTED', ''), ('F24', 'usb-debug', 'TBD', 'BLOCKED_PHYSICAL', ''),
        ('F25', 'af-scene-capture', 'TBD', 'NOT_IMPLEMENTED', ''), ('F26', 'bug-report', 'TBD', 'NOT_IMPLEMENTED', ''),
        ('F27', 'sd-volume-name', 'Yes', 'NOT_IMPLEMENTED', ''), ('F28', 'date-folders', 'Yes', 'NOT_IMPLEMENTED', ''),
    ]
    F = [row(i, n, a, s, e, 'Feature-specific implementation + emulator tests; an X70 pass is NOT an X100T pass') for i, n, a, s, e in feat]

    D = []
    dist_items = [
        ('The boot ROM loads a green-LED card', 'Missing X100T boot-ROM/physical evidence'),
        ('Our card dual-boots the stock firmware', 'Physical boot requirement'),
        ('A flash-free card applies an official update', 'Updater/recovery prerequisite first'),
        ('FujiMod boots from the card', 'Not authorized'),
        ('FujiMod installed as a firmware update', 'Not authorized'),
    ]
    for i, (t, te) in enumerate(dist_items, 1):
        D.append(row('D%02d' % i, t, 'X100T-specific', 'BLOCKED_PHYSICAL', '', te))

    legacy = S + E + C + F + D
    assert len(legacy) == 71, len(legacy)

    snap_legacy = dict(
        tracker_version='legacy-x70-71',
        snapshot_source='FujiMod X70 tracker snapshot as provided in the M21 audit document (user-reported)',
        snapshot_date='2026-11-12',
        category_counts=dict(static=12, emulator=15, camera=11, fujimod_features=28, sd_install=5, total=71),
        note='Plus 4 build/meta entries exist upstream (= 75 visible bullets); the user-requested checklist is the 71. '
             'An X70 pass is NEVER an X100T pass; no row is VERIFIED_OFFLINE merely because the X70 item is upstream-complete.',
        rows=legacy)

    local_mods = json.loads(Path('../../decomp/mods/fujimod.json').read_text())['mods']
    snap_current = dict(
        tracker_version='current-upstream-115', snapshot_date='2026-11-12',
        reported_category_counts=dict(static=15, emulator=18, camera=13, fujimod_features=62, sd_install=7, total=115),
        reported_provenance='M21 audit document (user-reported). NOT independently scraped from fujimod.com in this '
                            'milestone; a verbatim upstream scrape is OFFLINE-REMAINING. Counts recorded for tracking, not verified.',
        project_local_verified=dict(
            source='decomp/mods/fujimod.json (in-repo, verifiable)', module_count=len(local_mods), modules=local_mods,
            note='Repo-local current FujiMod mod set = 29 (adds raw-teleconverter over the legacy 28). The reported '
                 'upstream 62 FujiMod items exceed the local 29; the delta is upstream features not in this repo '
                 'snapshot, UNKNOWN/NOT_IMPLEMENTED for X100T until individually evidenced.'),
        new_capabilities_reported=['raw-teleconverter', 'multipass curves', 'film grain', 'Color Chrome', 'halation',
                                   'clarity', 'tone curve', 'zone focus', 'pixel map', 'software ND', 'OTA update'])

    db = dict(
        schema='m21-fujimod-tracker-1', firmware_sha256=FW,
        policy='Preserve both snapshots; never overwrite the legacy snapshot when upstream changes (new version '
               'instead). X70 pass != X100T pass. A related subsystem does not imply a feature is implemented. '
               'No physical/SD/install item is complete from emulator evidence.',
        allowed_statuses=['VERIFIED_OFFLINE', 'EMULATOR_ONLY', 'UNKNOWN', 'BLOCKED_PHYSICAL', 'NOT_IMPLEMENTED', 'N/A'],
        snapshots=[snap_legacy, snap_current])

    Path('reports/m21-prov').mkdir(parents=True, exist_ok=True)
    Path('reports/m21-prov/fujimod_tracker.json').write_text(json.dumps(db, indent=1))
    roll = Counter(r['x100t_status'] for r in legacy)
    print('legacy-71 built; status rollup:', dict(roll))
    print('current: local verified', len(local_mods), 'mods; reported upstream total 115')
    return roll, len(local_mods)


if __name__ == '__main__':
    build()
