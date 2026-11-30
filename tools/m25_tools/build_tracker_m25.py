# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 5: reconcile the FujiMod tracker.

Inputs (unchanged, read-only): reports/m22-prov/fujimod_tracker.json (legacy-x70-71 and current-upstream-115
snapshots) and the M23 roadmap categories. Output: reports/m25-prov/fujimod_tracker_m25.json with
  * both original snapshots copied verbatim (never edited),
  * one enriched record per original item (stable id, original wording, source snapshot, normalized feature,
    applicability, dependencies, implementation type, evidence, emulator tests, physical dependency, status,
    tractability, acceptance criteria, last verification date),
  * a legacy<->current crosswalk by exact source text, and
  * status counts before and after M25 with a reason for every change.
Status (implementation evidence) and tractability (how hard it is offline) are separate dimensions.
Offline only. No camera.
"""
import json
from collections import Counter
from pathlib import Path

TODAY = '2026-11-16'
SRC = Path('reports/m22-prov/fujimod_tracker.json')
OUT = Path('reports/m25-prov/fujimod_tracker_m25.json')

# Status upgrades made in M25, each with the evidence that justifies it. Keyed by exact source text.
UPGRADES = {
    'Update file registered, unpacked and its corpus exported': (
        'VERIFIED_OFFLINE', 'firmware hash 8c84b29e verified fail-closed; all 11 units match upstream fujimod unit '
        'SHA-256s (reports/m25-prov/upstream_unit_crosscheck.json); corpus exported in earlier milestones',
        ['test_m13_boot_static', 'test_m25_analysis::test_upstream_unit_hashes_all_match']),
    'Service-mode entry, debug gate and FF80 memory access located': (
        'VERIFIED_OFFLINE', 'located statically in M13/M14 (FF80 table, 0x24 handler); never invoked',
        ['test_m13_boot_static']),
    'Settings layout located': (
        'VERIFIED_OFFLINE', 'native setting IDs, C1-C7 slots and setting code tables located and exercised',
        ['test_custom_settings', 'test_native_menus']),
    'Boot': ('EMULATOR_ONLY', 'stock X100T 1.11 reaches REC (UI 3 / system 1) in the project emulator',
             ['test_real_rec', 'test_leads_and_emulator']),
    'Record picture': ('EMULATOR_ONLY', 'stock shutter capture saves a JPEG in the project emulator', ['test_capture']),
    'Control input': ('EMULATOR_ONLY', 'native key input drives menus and settings in recorded runs',
                      ['test_native_menus', 'test_custom_settings']),
    'Menus': ('EMULATOR_ONLY', 'native and nested menu navigation in recorded runs',
              ['test_native_menus', 'test_nested_menus']),
    'Film simulations': ('EMULATOR_ONLY', 'all stock films selected and rendered in UI 3 / system 1',
                         ['test_card_and_sweep', 'test_film_menu']),
    'Playback picture': ('EMULATOR_ONLY', 'native playback with FilmMode metadata in recorded runs', ['test_playback']),
    'SD': ('EMULATOR_ONLY', 'stock-formatted virtual card used by REC and capture', ['test_card_and_sweep']),
}
FEATURE_NOTES = {
    'recipes': 'M25 adds a host-only recipe editor whose output is accepted by the real card parser '
               '(tests/test_m25_recipe_editor.py). Status stays EMULATOR_ONLY.',
    'film-editor': 'NOT the M25 host recipe editor: film-editor is an on-camera FujiMod UI. Still NOT_IMPLEMENTED.',
}
ROADMAP = {}   # feature -> tractability (from M23 X100T_FEATURE_ROADMAP.md categories)
for name in ('menu-theme', 'overlay-opacity', 'menu-order', 'hud-layout', 'menu-animations', 'hide-films', 'date-stamp',
             'sd-volume-name', 'date-folders', 'recipe-exif'):
    ROADMAP[name] = 'EMULATOR_ONLY_CANDIDATE'
for name in ('film-sims', 'card-films', 'recipes', 'aspect-ratio', 'framing-guideline', 'film-editor', 'controls',
             'snap-focus', 'noise-reduction', 'highlight-meter', 'color-chrome', 'halation', 'film-grain', 'clarity',
             'tone-curve', 'tone-steps', 'd-range-priority', 'film-borders', 'light-leaks', 'multipass-curves',
             'zone-focus', 'software-nd', 'digital-focal-length', 'focalized-ui', 'raw-view', 'raw-exposure'):
    ROADMAP[name] = 'PARTIAL_OFFLINE'
for name in ('usb-debug', 'hdmi-rec', 'pixel-map', 'hardware-divide', 'f-log', 'surround-view', 'desqueeze',
             'desqueeze-jpeg', 'jpeg-max', 'live-view-speedups', 'sd-boot-v2-runtime',
             'sd-boot-v2-stage1-internal-flash-install', 'ota-update', 'internal-data-backup', 'startup-shutdown-screen'):
    ROADMAP[name] = 'HARDWARE_BLOCKED'


def category_of(rid):
    return {'S': 'static', 'E': 'emulator', 'C': 'camera', 'F': 'fujimod_feature', 'D': 'sd_install',
            'B': 'fujimod_build'}[rid[0]]


def enrich(row, snapshot, category):
    text = row['source_text']
    status = row['x100t_status']
    evidence, tests = row.get('evidence', ''), []
    changed = None
    if text in UPGRADES and status != UPGRADES[text][0]:
        changed = dict(before=status, after=UPGRADES[text][0], reason=UPGRADES[text][1])
        status, evidence, tests = UPGRADES[text][0], UPGRADES[text][1], UPGRADES[text][2]
    is_feature = category == 'fujimod_feature'
    physical = category in ('camera', 'sd_install') or status == 'BLOCKED_PHYSICAL'
    if is_feature:
        tract = ROADMAP.get(text, 'UNASSESSED')
        impl = 'feature'
    else:
        tract = {'static': 'OFFLINE_STATIC', 'emulator': 'OFFLINE_EMULATOR', 'camera': 'PHYSICAL',
                 'sd_install': 'PHYSICAL', 'fujimod_build': 'OFFLINE_BUILD'}[category]
        impl = 'checkpoint'
        if category == 'emulator' and ('SD boot' in text or 'Firmware update' in text or 'updater' in text):
            tract = 'OFFLINE_EMULATOR_BLOCKED_ON_BOOT_PATCH'
    return dict(
        stable_id='%s:%s' % (snapshot, row['id']), item_id=row['id'], original_text=text, source_snapshot=snapshot,
        category=category, normalized_feature=text if is_feature else 'checkpoint:%s' % category,
        x100t_applicable=row.get('x100t_applicable', 'Yes'), implementation_type=impl,
        dependencies=_deps(text, category), existing_x100t_evidence=evidence, emulator_tests=tests,
        physical_dependency=physical, status=status, tractability=tract,
        acceptance_criteria=_acceptance(category, text), note=FEATURE_NOTES.get(text, ''),
        last_verified=TODAY, status_change=changed)


def _deps(text, category):
    if category in ('camera', 'sd_install'):
        return ['X100T owner and camera', 'physical-safety gates (X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md)']
    if text in ('film-editor',):
        return ['lib/menu port', 'verified code region or upstream heap execution', 'film-sims', 'card-films']
    if text in ('film-grain', 'color-chrome', 'halation', 'clarity', 'tone-curve'):
        return ['still image pipeline hooks', 'verified code region or upstream heap execution']
    if category == 'emulator' and 'SD boot' in text:
        return ['boot-patch facts (upstream catalog/firmware/x100t/1.11/boot-patch.generated.json)']
    return []


def _acceptance(category, text):
    if category == 'fujimod_feature':
        return 'X100T emulator tests demonstrate the feature end to end; physical status needs a camera run'
    if category == 'emulator':
        return 'a passing X100T emulator test that exercises "%s"' % text
    if category == 'static':
        return 'X100T-specific static evidence recorded with addresses or hashes'
    return 'physical camera evidence under a separately authorized process'


def build():
    src = json.loads(SRC.read_text())
    snaps = {s['tracker_version']: s for s in src['snapshots']}
    legacy, current = snaps['legacy-x70-71'], snaps['current-upstream-115-2026-11-12']
    records = []
    for row in legacy['rows']:
        records.append(enrich(row, 'legacy-x70-71', category_of(row['id'])))
    for group, rows in current['rows'].items():
        cat = {'static': 'static', 'emulator': 'emulator', 'camera': 'camera', 'fujimod_build': 'fujimod_build',
               'fujimod_features': 'fujimod_feature', 'sd_install': 'sd_install'}[group]
        for row in rows:
            records.append(enrich(row, 'current-upstream-115-2026-11-12', cat))
    leg = [r for r in records if r['source_snapshot'] == 'legacy-x70-71']
    cur = [r for r in records if r['source_snapshot'] != 'legacy-x70-71']
    cur_by_text = {}
    for r in cur:
        cur_by_text.setdefault(r['original_text'], []).append(r['stable_id'])
    crosswalk = [dict(legacy=r['stable_id'], text=r['original_text'], current=cur_by_text.get(r['original_text'], []))
                 for r in leg]
    feats_leg = {r['original_text'] for r in leg if r['category'] == 'fujimod_feature'}
    feats_cur = {r['original_text'] for r in cur if r['category'] == 'fujimod_feature'}

    def counts(rs, field='status'):
        return dict(Counter(r[field] for r in rs))

    before_leg = Counter(r['status_change']['before'] if r['status_change'] else r['status'] for r in leg)
    before_cur = Counter(r['status_change']['before'] if r['status_change'] else r['status'] for r in cur)
    db = dict(
        schema='m25-fujimod-tracker-1', generated=TODAY,
        source_snapshots_verbatim=dict(legacy=legacy, current=current),
        status_definitions=dict(
            VERIFIED_OFFLINE='X100T-specific offline evidence (static facts with addresses/hashes) for a checkpoint; '
                             'never used for a feature that needs the camera',
            EMULATOR_ONLY='a passing test in the project X100T emulator demonstrates it; not camera evidence',
            NOT_IMPLEMENTED='no X100T implementation', UNKNOWN='not assessed or not evidenced',
            BLOCKED_PHYSICAL='needs camera/SD hardware under a separate authorization', **{'N/A': 'not applicable, reason recorded'}),
        tractability_definitions=dict(
            EMULATOR_ONLY_CANDIDATE='likely implementable and testable in the emulator', PARTIAL_OFFLINE='needs mapping work, no hardware writes',
            HARDWARE_BLOCKED='needs hardware', UNASSESSED='not yet assessed',
            OFFLINE_STATIC='static evidence possible', OFFLINE_EMULATOR='emulator evidence possible',
            OFFLINE_EMULATOR_BLOCKED_ON_BOOT_PATCH='emulator path depends on boot-patch work', PHYSICAL='camera only',
            OFFLINE_BUILD='a build artifact (we do not build installable artifacts)'),
        records=records, crosswalk=crosswalk,
        feature_crosswalk=dict(legacy_features=len(feats_leg), current_features=len(feats_cur),
                               shared=sorted(feats_leg & feats_cur), legacy_only=sorted(feats_leg - feats_cur),
                               current_only=sorted(feats_cur - feats_leg)),
        counts=dict(
            legacy_items=len(leg), current_items=len(cur),
            legacy_status_before=dict(before_leg), legacy_status_after=counts(leg),
            current_status_before=dict(before_cur), current_status_after=counts(cur),
            current_feature_status_after=counts([r for r in cur if r['category'] == 'fujimod_feature']),
            current_feature_tractability=counts([r for r in cur if r['category'] == 'fujimod_feature'], 'tractability')),
        changes=[dict(id=r['stable_id'], text=r['original_text'], **r['status_change']) for r in records if r['status_change']])
    OUT.write_text(json.dumps(db, indent=1))
    c = db['counts']
    print('legacy', c['legacy_items'], 'before', c['legacy_status_before'], 'after', c['legacy_status_after'])
    print('current', c['current_items'], 'before', c['current_status_before'], 'after', c['current_status_after'])
    print('features', c['current_feature_status_after'], c['current_feature_tractability'])
    fc = db['feature_crosswalk']
    print('feature crosswalk legacy %d current %d shared %d legacy_only %s current_only %d'
          % (fc['legacy_features'], fc['current_features'], len(fc['shared']), fc['legacy_only'], len(fc['current_only'])))
    print('changes', len(db['changes']))


if __name__ == '__main__':
    build()
