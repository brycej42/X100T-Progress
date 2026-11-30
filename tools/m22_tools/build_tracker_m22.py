# SPDX-License-Identifier: GPL-2.0-or-later
"""M22 Gate 4: versioned FujiMod tracker DB with the FETCHED current-115 snapshot.

Legacy-71 snapshot carried from M21 (user-provided X70 tracker). Current-115 snapshot built from the live
fujimod.com fetch (reports/m22-tools/fujimod_checker/fujimod_x100t_111_fetch_2026-11-12.json), classified for
X100T with project evidence. Provenance preserved: the X100T block is the fetch agent's extraction of the page
body, faithfully reported, not byte-verbatim raw HTML. No snapshot overwrites another. Offline only. No camera.
"""
import json
from pathlib import Path

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
FETCH = 'reports/m22-tools/fujimod_checker/fujimod_x100t_111_fetch_2026-11-12.json'

# X100T status per current feature: only EMULATOR_ONLY where the project has emulator evidence; else NOT_IMPLEMENTED.
EMU = {'film-sims', 'card-films', 'recipes'}
EMU_EVIDENCE = {
    'film-sims': '11 stock films swept + 6 added films render (X100T_FILM_*)',
    'card-films': '16 card films, full lifecycle (X100T_FILM_CARDS/FILM_EDITOR_CONTRACTS)',
    'recipes': 'tone/DR/WB recipes, persistence (X100T_CUSTOM_SETTINGS)'}


def classify_feature(name):
    if name in EMU:
        return 'EMULATOR_ONLY', EMU_EVIDENCE[name]
    return 'NOT_IMPLEMENTED', 'no X100T-specific proof; upstream marks X100T FujiMod "Not yet"'


def build():
    fetch = json.loads(Path(FETCH).read_text())
    x = fetch['x100t_1_11']

    def rows_from(cat, tasks, default_status, physical=False):
        out = []
        for i, t in enumerate(tasks, 1):
            out.append(dict(id='%s%02d' % (cat, i), source_text=t, x100t_applicable='Yes',
                            x100t_status=default_status, evidence='', physical_required=physical))
        return out

    static = rows_from('S', x['static_analysis']['tasks'], 'UNKNOWN')
    emu = rows_from('E', x['emulator']['tasks'], 'UNKNOWN')
    # emulator SD/updater/boot rows are BLOCKED_PHYSICAL for the camera equivalent; the emulator variant is UNKNOWN
    cam = rows_from('C', x['camera']['tasks'], 'BLOCKED_PHYSICAL', physical=True)
    build_items = rows_from('B', x['fujimod']['build_items'], 'NOT_IMPLEMENTED')
    feat = []
    for i, name in enumerate(x['fujimod']['feature_items'], 1):
        st, ev = classify_feature(name)
        feat.append(dict(id='F%02d' % i, source_text=name, x100t_applicable='Yes', x100t_status=st,
                         evidence=ev, physical_required=False))
    sd = rows_from('D', x['sd_card_and_install']['tasks'], 'BLOCKED_PHYSICAL', physical=True)

    current = dict(
        tracker_version='current-upstream-115-2026-11-12',
        snapshot_date='2026-11-12',
        source=fetch['source'], provenance=fetch['provenance'], page_updated=fetch['page_updated_banner'],
        category_counts=dict(static=len(static), emulator=len(emu), camera=len(cam),
                             fujimod=len(build_items) + len(feat), sd_install=len(sd),
                             total=len(static) + len(emu) + len(cam) + len(build_items) + len(feat) + len(sd)),
        upstream_done=dict(static='6 of 15', emulator='4 of 18', camera='Needs an owner',
                           fujimod='Not yet', sd_install='Not yet'),
        rows=dict(static=static, emulator=emu, camera=cam, fujimod_build=build_items, fujimod_features=feat, sd_install=sd))

    # legacy-71 carried from the M21 tracker (unchanged)
    legacy = None
    m21 = Path('reports/m21-prov/fujimod_tracker.json')
    if m21.exists():
        for s in json.loads(m21.read_text())['snapshots']:
            if s['tracker_version'] == 'legacy-x70-71':
                legacy = s
                break

    db = dict(schema='m22-fujimod-tracker-1', firmware_sha256=FW,
              policy='Preserve every snapshot; never overwrite. X70 pass != X100T pass. Upstream marks ALL X100T '
                     'FujiMod/camera/SD "Not yet"/"Needs an owner", so no X100T row is upstream-complete. No '
                     'feature is COMPLETE without X100T-specific proof; a related subsystem does not imply a feature.',
              allowed_statuses=['VERIFIED_IN_EMULATION', 'VERIFIED_OFFLINE', 'EMULATOR_ONLY', 'NOT_IMPLEMENTED',
                                'UNKNOWN', 'BLOCKED_PHYSICAL', 'N/A'],
              snapshots=[s for s in (legacy, current) if s])
    Path('reports/m22-prov').mkdir(parents=True, exist_ok=True)
    Path('reports/m22-prov/fujimod_tracker.json').write_text(json.dumps(db, indent=1))
    # also emit the structured per-snapshot files the directive asks for
    cdir = Path('reports/m22-tools/fujimod_checker')
    cdir.mkdir(parents=True, exist_ok=True)
    Path(cdir / 'current-115-2026-11-12.json').write_text(json.dumps(current, indent=1))
    if legacy:
        Path(cdir / 'legacy-71.json').write_text(json.dumps(legacy, indent=1))
    from collections import Counter
    roll = Counter(r['x100t_status'] for r in feat)
    print('current-115 built; feature status rollup:', dict(roll))
    print('counts:', current['category_counts'])


if __name__ == '__main__':
    build()
