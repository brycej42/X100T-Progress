# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 (copied from M86's write_end_record.py; X100T_M87_SEAL.md): write records/m87-end as a snapshot seal
(src/x100t_dev/seal_snapshot.py, X100T_M69_HISTORICAL_INTEGRITY.md) with M86's scope plus M87's evidence
(reports/m87-prov recursively, the M87 tools, sources and tests; the last block of main) and M86's. Every sealed file's
bytes are archived under objects/; sources.sha256 keeps the established manifest form. Logs and metadata are written
beside the manifest, never in it. Refuses to overwrite.

Reads Jake's checkout with read-only git commands only (no optional locks). Offline. Runs under the M87 write guard,
which allows records/m87-end* and refuses every earlier milestone's evidence."""
import hashlib
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV  # noqa: E402  (installs the write guard)

OUT = DEV / 'records/m87-end'
JAKE = Path(r'<PRIVATE_CHECKOUT>')
FIRMWARE = DEV.parents[1] / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
FIRMWARE_SHA = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
MODULES = ('__init__.py', 'hide_films_page.py', 'recipe_exif.py', 'recipe_editor.py', 'still_effects.py', 'card_exchange.py',
           'recipe_library.py', 'recipe_browser.py', 'host_grain.py', 'emulator_identity.py', 'launch.py', 'custom_run.py',
           'film_surfaces.py', 'nested_menu_run.py', 'code_buffer_commit.py', 'film_menu.py', 'test_chart.py', 'fx_menu.py', 'chart_route.py', 'two_boot.py', 'power_cycle.py', 'memory_layout.py', 'film_transfer.py', 'film_processing_mod.py', 'acros_recipes.py', 'x100vi_films.py', 'film_sources.py', 'film_assets.py', 'stock_film_model.py', 'negative_model.py', 'write_guard.py', 'seal_snapshot.py')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(['git', '--no-optional-locks', '-C', str(JAKE), *args], capture_output=True, text=True,
                          check=True).stdout


def check_inputs(files):
    """M72 (the M70 empty-log seal, X100T_M72_HANDOFF.md): refuse to seal a file that is still being written by the
    sealing step itself. M70's first seal captured its own empty `reports/m70-end-write.log`, opened by the shell's
    redirection before the file list was built. Refused: any empty `*.log` file, and any file whose name ends in
    `-write.log` (the seal's own log, which belongs outside the manifest). M76: the same for `.out` files (the first M76
    seal captured its own empty `reports/m76-end-write.out`; records/m76-end-failed-1)."""
    bad = [str(p) for p in files if p.suffix in ('.log', '.out') and (p.stem.endswith('-write') or p.stat().st_size == 0)]
    if bad:
        raise SystemExit('refusing to seal logs still being written: ' + ', '.join(bad))


def main():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    if FIRMWARE.stat().st_size != 53086984 or sha(FIRMWARE) != FIRMWARE_SHA:
        raise SystemExit('firmware does not verify')
    sys.path.insert(0, str(DEV / 'src'))
    from x100t_dev import emulator_identity
    emulator = emulator_identity.select()
    files = sorted(DEV.glob('*.md'))
    files += sorted(p for p in (DEV / 'reports').glob('m*_tools/*.py'))
    files += sorted(p for p in (DEV / 'reports/m85-prov').rglob('*') if p.is_file())
    files += sorted((DEV / 'tests').glob('test_m[45678][0-9]_*.py')) + [DEV / 'tests/conftest.py']
    files += [DEV / 'src/x100t_dev' / n for n in MODULES]
    files += [DEV / 'shims/sitecustomize.py', DEV / 'x100t-run.sh']
    files += [DEV / 'mod' / n for n in ('x100t_fx_recipes.c', 'x100t_fx_profiles.c', 'x100t_fx_settings.h')]
    runs = DEV / 'reports/custom-run'
    files += sorted(p for p in runs.glob('m85-*') if p.is_file())
    files += sorted(p for p in (DEV / 'reports').glob('m85-*') if p.is_file())
    files += sorted(p for d in ('adapted/taylor', 'adapted/x100t/halation') for p in (DEV / d).rglob('*') if p.is_file())
    files += [DEV / 'reports/m57_tools/inventory_updates.json', DEV / 'reports/m58_tools/inventory_updates.json', DEV / 'mod/x100t_clarity.c', DEV / 'mod/x100t_clarity.h', DEV / 'mod/x100t_still_effects.c', DEV / 'mod/x100t_fx_settings.c',
              DEV / 'mod/x100t_still_entry.S', DEV / 'src/x100t_dev/fx_value_extents.json']
    files += sorted((DEV / 'reports/launch-log').glob('*.json'))
    files += [DEV / 'src/x100t_dev/fx_value_extents.json', DEV / 'src/x100t_dev/recipe_editor.py', DEV / 'adapted/x100t/icons/light-leaks.gvff', DEV / 'adapted/x100t/icons/light_leaks_icon.py', DEV / 'adapted/x100t/icons/film-borders.gvff', DEV / 'adapted/x100t/icons/film_borders_icon.py', DEV / 'mod/x100t_film_borders.c', DEV / 'mod/x100t_film_borders.h', DEV / 'src/x100t_dev/custom_run.py', DEV / 'mod/x100t_fx_settings.h', DEV / 'mod/x100t_fx_settings.c', DEV / 'mod/x100t_still_entry.S']
    files += [DEV / 'mod/x100t_light_leaks.c', DEV / 'mod/x100t_light_leaks.h', DEV / 'mod/x100t_fx_recipes.c', DEV / 'mod/x100t_still_effects.c']
    files += [DEV / 'tests/test_clang_abi_harness.py', DEV / 'tests/test_m12_records.py', DEV / 'tests/test_m38_gates.py', DEV / 'reports/rec-sweep-1/rec-sweep.json']
    files += [DEV / 'reports/film-processing' / d / n for d in ('build', 'build-m51-reproduction') for n in ('manifest.json', 'emulated-ram-region.bin', 'recipes.gen.c')]
    files += sorted((DEV / 'tests/host').glob('*.c')) + [DEV / 'reports/m48_tools/peek-reset.json', DEV / 'adapted/x100t/icons/recipes.gvff', DEV / 'adapted/x100t/icons/recipes_icon.py', DEV / 'mod/x100t_fx_directory.c'] + sorted((DEV / 'reports/m49_tools').glob('*.json')) + sorted((DEV / 'reports/m50_tools').glob('*.json')) + sorted((DEV / 'reports/m51_tools').glob('*.json')) + sorted((DEV / 'reports/m52_tools').glob('*.json')) + sorted((DEV / 'reports/m53_tools').glob('*.json')) + sorted((DEV / 'reports/m54_tools').glob('*.json')) + sorted((DEV / 'reports/m55_tools').glob('*.json')) + sorted((DEV / 'reports/m56_tools').glob('*.json')) + sorted((DEV / 'reports/m57_tools').glob('*.json')) + sorted((DEV / 'reports/m58_tools').glob('*.json')) + sorted((DEV / 'reports/m58_tools').glob('*.sh')) + [DEV / 'reports/m58_tools/__init__.py', DEV / 'reports/m59_tools/__init__.py', DEV / 'reports/m60_tools/__init__.py', DEV / 'reports/m63_tools/__init__.py', DEV / 'reports/m63_tools/__init__.py', DEV / 'reports/m63_tools/__init__.py'] + sorted((DEV / 'experimental/m63_loader').glob('*.py')) + [DEV / 'reports/m57_tools/__init__.py', DEV / 'reports/m49_tools/__init__.py', DEV / 'reports/m50_tools/__init__.py', DEV / 'reports/m51_tools/__init__.py', DEV / 'reports/m52_tools/__init__.py', DEV / 'reports/m53_tools/__init__.py', DEV / 'reports/m54_tools/__init__.py', DEV / 'reports/m55_tools/__init__.py', DEV / 'reports/m56_tools/__init__.py']
    files += [DEV / 'mod/x100t_date_stamp.c', DEV / 'mod/x100t_date_stamp.h', DEV / 'adapted/x100t/icons/date-stamp.gvff', DEV / 'adapted/x100t/icons/date_stamp_icon.py', DEV / 'mod/x100t_fx_profiles.c']
    files += [DEV / 'mod' / n for n in ('x100t_negative.c', 'x100t_negative.h', 'x100t_negative_table.generated.h')]
    # M64: MONOCHROMATIC COLOR and UPDATE RECIPE sources, icons, run plans and the trial log
    files += sorted((DEV / 'mod').glob('x100t_mono_color.*')) + sorted((DEV / 'adapted/x100t/icons').glob('mono*'))
    files += sorted((DEV / 'reports/m64_tools').glob('*.json')) + [DEV / 'reports/m64_tools/__init__.py', DEV / 'src/x100t_dev/fx_menu.py', DEV / 'src/x100t_dev/memory_layout.py']
    # M65: RAW CONVERSION, availability, capacity and fault-injection tools and their inputs
    files += sorted((DEV / 'reports/m65_tools').glob('*.json')) + [DEV / 'src/x100t_dev/still_effects.py', DEV / 'src/x100t_dev/fx_menu.py']
    # M66: card-film, SETTING CONTROL, conversion-effect and WB SHIFT tools and their inputs; the policy and conversion sources
    files += sorted((DEV / 'reports/m66_tools').glob('*.json')) + [DEV / 'reports/m66_tools/__init__.py', DEV / 'mod/x100t_fx_settings.c',
              DEV / 'mod/x100t_fx_profiles.c', DEV / 'mod/x100t_fx_recipes.c', DEV / 'mod/x100t_still_effects.c', DEV / 'mod/x100t_still_entry.S',
              DEV / 'src/x100t_dev/fx_menu.py', DEV / 'src/x100t_dev/film_menu.py', DEV / 'src/x100t_dev/fx_value_extents.json']
    # M67: active recipe, UNSELECT and COMPARE sources; the Track A/B/D tools and their inputs; the runner option
    files += sorted((DEV / 'reports/m67_tools').glob('*.json')) + [DEV / 'reports/m67_tools/__init__.py', DEV / 'mod/x100t_fx_settings.h',
              DEV / 'src/x100t_dev/memory_layout.py', DEV / 'src/x100t_dev/still_effects.py', DEV / 'experimental/m63_loader/run.py',
              DEV / 'tests/host/parser_host.c']
    # M68: Track A/C/D tools and their inputs; the runner steps WAITW, UNTILJPG, TRACE; the diagnostic-only lease survey
    files += sorted((DEV / 'reports/m68_tools').glob('*.json')) + [DEV / 'reports/m68_tools/__init__.py',
              DEV / 'experimental/m63_loader/run.py', DEV / 'mod/x100t_still_effects.c']
    # M69: wireless, scene, Fn/Q and storage tools and inputs; the runner steps DEV, GPIO and --sensor-scene; snapshot seals
    files += sorted((DEV / 'reports/m69_tools').glob('*.json')) + [DEV / 'reports/m69_tools/__init__.py',
              DEV / 'experimental/m63_loader/run.py', DEV / 'src/x100t_dev/seal_snapshot.py',
              DEV / 'tests/test_m69_seal_snapshot.py']
    # M70: scene, run, measurement, still-engine, shutter and trace tools and inputs; the runner step DUMP
    files += sorted((DEV / 'reports/m70_tools').glob('*.json')) + [DEV / 'reports/m70_tools/__init__.py',
              DEV / 'experimental/m63_loader/run.py']
    # M72: register-writer, gain-grid, matcher, memory, capability tools and inputs; the runner steps BW/BWE; the
    # EXR II index, blocker database and capability matrix companions
    files += sorted((DEV / 'reports/m71_tools').glob('*.json')) + [DEV / 'reports/m71_tools/__init__.py',
              DEV / 'experimental/m63_loader/run.py'] + sorted(DEV.glob('X100T_*.json'))
    files += sorted((DEV / 'reports/m72_tools').glob('*.json')) + [DEV / 'reports/m72_tools/__init__.py']
    # M72: half-step tone source and host harness, its menu, layout, recipe and editor changes; the measurement, EXR II,
    # capability and ledger tools and their inputs. M73: the RECIPES cursor (recipes, entry), the M73 tools, the run
    # template and the firmware adjustment-block copy (reports/m73-prov)
    files += sorted((DEV / 'reports/m73_tools').glob('*.json')) + [DEV / 'reports/m73_tools/__init__.py',
              DEV / 'mod/x100t_tone.c', DEV / 'tests/host/tone_host.c', DEV / 'tests/host/parser_host.c',
              DEV / 'src/x100t_dev/fx_menu.py', DEV / 'src/x100t_dev/memory_layout.py', DEV / 'src/x100t_dev/recipe_editor.py',
              DEV / 'src/x100t_dev/still_effects.py', DEV / 'tests/test_m25_recipe_editor.py', DEV / 'tests/test_parser_host.py',
              DEV / 'reports/m73_tools/run-one.sh.in', DEV / 'mod/x100t_still_entry.S', DEV / 'mod/x100t_fx_recipes.c']
    # M74: the runner corrections (scene and controls after PO, --face-results), the M74 tools, their inputs and template
    files += sorted((DEV / 'reports/m74_tools').glob('*.json')) + [DEV / 'reports/m74_tools/__init__.py',
              DEV / 'reports/m74_tools/run-one.sh.in', DEV / 'experimental/m63_loader/run.py', DEV / 'mod/x100t_still_effects.c',
              DEV / 'mod/x100t_tone.c']
    # M75: IMAGE SIZE aspect sources, the M75 tools' inputs and run template, and the tests whose pins M75 corrected
    files += sorted((DEV / 'reports/m75_tools').glob('*.json')) + [DEV / 'reports/m75_tools/run-one.sh.in', DEV / 'reports/m75_tools/__init__.py',
              DEV / 'mod/x100t_shape.c', DEV / 'mod/x100t_shape.h', DEV / 'mod/x100t_fx_settings.c', DEV / 'mod/x100t_fx_settings.h',
              DEV / 'mod/x100t_still_entry.S', DEV / 'src/x100t_dev/still_effects.py', DEV / 'src/x100t_dev/fx_menu.py',
              DEV / 'tests/test_custom_settings.py', DEV / 'tests/host/settings_host.c']
    # M76: text entry and RENAME RECIPE sources, the six-ratio shape table, -Oz, the M76 tools' inputs, run template and
    # regression scripts, the host stubs, and the tests whose pins M76 corrected
    files += sorted((DEV / 'reports/m76_tools').glob('*.json')) + sorted((DEV / 'reports/m76_tools').glob('*.sh')) + [
              DEV / 'reports/m76_tools/run-one.sh.in', DEV / 'reports/m76_tools/__init__.py',
              DEV / 'mod/x100t_text_entry.c', DEV / 'mod/x100t_text_entry.h', DEV / 'mod/x100t_fx_recipes.c',
              DEV / 'mod/x100t_fx_settings.c', DEV / 'mod/x100t_fx_settings.h', DEV / 'mod/x100t_shape.c', DEV / 'mod/x100t_shape.h',
              DEV / 'src/x100t_dev/still_effects.py', DEV / 'src/x100t_dev/fx_menu.py', DEV / 'src/x100t_dev/memory_layout.py',
              DEV / 'tests/host/settings_host.c', DEV / 'tests/host/parser_host.c', DEV / 'tests/test_parser_host.py']
    # M77: naming at creation (text entry, recipes, menu), the structural seal isolation, the experimental build selection
    # and EYE / --access-point runner options, the M77 tools and their inputs, and the tests M77 added or corrected
    files += sorted((DEV / 'reports/m77_tools').glob('*.json')) + [DEV / 'reports/m77_tools/run-one.sh.in', DEV / 'reports/m77_tools/__init__.py',
              DEV / 'mod/x100t_text_entry.c', DEV / 'mod/x100t_text_entry.h', DEV / 'mod/x100t_fx_recipes.c',
              DEV / 'src/x100t_dev/fx_menu.py', DEV / 'src/x100t_dev/seal_snapshot.py', DEV / 'tests/host/parser_host.c',
              DEV / 'tests/test_m38_gates.py', DEV / 'tests/test_m69_seal_snapshot.py'] + sorted((DEV / 'experimental/m63_loader').glob('*.py'))
    # M78: the VIGNETTE engine (copied unchanged) and its integration, the rename-unchanged rule, candidate builds 6-8
    # in the loader and the --phone/--capability-reply/--overlay runner options, the M78 tools and inputs, and the tests
    # M78 added or whose pins it corrected
    files += sorted(p for p in (DEV / 'adapted/upstream-m78').rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files += sorted((DEV / 'reports/m78_tools').glob('*.json')) + sorted((DEV / 'reports/m78_tools').glob('*.sh')) + [
              DEV / 'reports/m78_tools/run-one.sh.in', DEV / 'reports/m78_tools/__init__.py',
              DEV / 'mod/x100t_text_entry.c', DEV / 'mod/x100t_still_effects.c', DEV / 'mod/x100t_fx_settings.c',
              DEV / 'mod/x100t_fx_settings.h', DEV / 'src/x100t_dev/still_effects.py', DEV / 'tests/host/vignette_host.c',
              DEV / 'tests/test_m51_memory.py'] + sorted((DEV / 'experimental/m63_loader').glob('*.py'))
    # M79: VIGNETTE as effect value 22 on CREATIVE EFFECTS (settings, recipes, still pass, menu, runner helper), candidate
    # build 9 in the loader, the M79 tools and inputs, and the tests M79 added or whose pins it corrected
    files += sorted((DEV / 'reports/m79_tools').glob('*.json')) + sorted((DEV / 'reports/m79_tools').glob('*.sh')) + [
              DEV / 'reports/m79_tools/__init__.py', DEV / 'mod/x100t_fx_settings.h', DEV / 'mod/x100t_fx_settings.c',
              DEV / 'mod/x100t_fx_recipes.c', DEV / 'mod/x100t_still_effects.c', DEV / 'src/x100t_dev/fx_menu.py',
              DEV / 'src/x100t_dev/still_effects.py', DEV / 'src/x100t_dev/custom_run.py', DEV / 'tests/test_m38_gates.py',
              DEV / 'tests/test_parser_host.py'] + sorted((DEV / 'experimental/m63_loader').glob('*.py'))
    # M80: native playback identity (opt-in hooks), the HEAP key, the supervisor and its tests, the M80 tools and inputs,
    # and the tests M80 added or whose pins it corrected
    files += sorted((DEV / 'reports/m80_tools').glob('*.json')) + sorted((DEV / 'reports/m80_tools').glob('*.sh')) + [
              DEV / 'reports/m80_tools/__init__.py', DEV / 'mod/x100t_playback.c', DEV / 'src/x100t_dev/still_effects.py',
              DEV / 'tests/host/playback_host.c', DEV / 'tests/test_m80_playback.py', DEV / 'tests/test_m78_standing.py',
              DEV / 'tests/test_m77_naming_and_builds.py'] + sorted((DEV / 'experimental/m80_supervisor').glob('*.py'))
    # M81: the encoder size index hook, the RAF geometry transform, SMOOTH SKIN (engine copied unchanged) and the
    # pipeline-memory instrumentation behind their defines, build 10 in the loader and the runner's power check, the M81
    # tools and inputs, and the tests M81 added or whose pins it corrected
    files += sorted(p for p in (DEV / 'adapted/upstream-m81').rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files += sorted((DEV / 'reports/m81_tools').glob('*.json')) + sorted((DEV / 'reports/m81_tools').glob('*.sh')) + [
              DEV / 'reports/m81_tools/__init__.py', DEV / 'mod/x100t_playback.c', DEV / 'mod/x100t_raf_geometry.c',
              DEV / 'mod/x100t_shape.c', DEV / 'mod/x100t_shape.h', DEV / 'mod/x100t_still_effects.c', DEV / 'mod/x100t_fx_memory.c',
              DEV / 'src/x100t_dev/still_effects.py', DEV / 'tests/host/playback_host.c', DEV / 'tests/host/raf_host.c',
              DEV / 'tests/test_m80_playback.py'] + sorted((DEV / 'experimental/m63_loader').glob('*.py'))
    # M82: SMOOTH SKIN as a native setting, the ARM entry marks and the Thumb-2 interworking checks, the M82 tools and
    # inputs, and the tests M82 added or whose pins it corrected
    files += sorted((DEV / 'reports/m82_tools').glob('*.json')) + sorted((DEV / 'reports/m82_tools').glob('*.sh')) + [
              DEV / 'reports/m82_tools/__init__.py', DEV / 'mod/x100t_fx_directory.c', DEV / 'src/x100t_dev/fx_menu.py']
    # M83: a private upstream change kernel status-word correction for Thumb images, B-26 partial recipes (tone_effects lists), the write
    # guard and its interpreter hook, the M83 tools and inputs, and the tests M83 added or whose pins it corrected
    files += sorted((DEV / 'reports/m83_tools').glob('*.json')) + sorted((DEV / 'reports/m83_tools').glob('*.sh')) + [
              DEV / 'reports/m83_tools/__init__.py', DEV / 'mod/x100t_fx_recipes.c', DEV / 'src/x100t_dev/still_effects.py',
              DEV / 'src/x100t_dev/write_guard.py', DEV / 'shims/sitecustomize.py', DEV / 'tests/test_m38_gates.py',
              DEV / 'tests/test_m79_vignette_native.py']
    # M84: the default switch (playback hooks and Thumb-2 for the four files), the opt-in framing source and its host
    # harness, the M84 tools and inputs, and the test M84 corrected (test_m80_playback) and added (test_m84_framing)
    files += sorted((DEV / 'reports/m84_tools').glob('*.json')) + sorted((DEV / 'reports/m84_tools').glob('*.sh')) + [
              DEV / 'reports/m84_tools/__init__.py', DEV / 'src/x100t_dev/still_effects.py', DEV / 'mod/x100t_framing.c',
              DEV / 'tests/host/framing_host.c', DEV / 'tests/test_m80_playback.py', DEV / 'tests/test_m84_framing.py']
    # M85: the framing hook moved to the display composer (source and host harness), the blocker database generator and
    # its input, build 11 in the loader and the runner's --data-cache-timing, the M85 tools and inputs, and the tests M85
    # added (test_m85_*) or whose pins it corrected (test_m77_naming_and_builds, test_m78_standing, test_m83_evidence,
    # test_m84_framing, experimental/m63_loader/test_loader)
    files += sorted((DEV / 'reports/m85_tools').glob('*.json')) + sorted((DEV / 'reports/m85_tools').glob('*.sh')) + [
              DEV / 'reports/m85_tools/__init__.py', DEV / 'mod/x100t_framing.c', DEV / 'tests/host/framing_host.c',
              DEV / 'tests/test_m84_framing.py', DEV / 'tests/test_m77_naming_and_builds.py', DEV / 'tests/test_m78_standing.py',
              DEV / 'tests/test_m83_evidence.py', DEV / 'experimental/m63_loader/loader.py', DEV / 'experimental/m63_loader/run.py',
              DEV / 'experimental/m63_loader/test_loader.py', DEV / 'src/x100t_dev/still_effects.py']
    # M86: playback film icons, the photo record and CUSTOM SETTINGS BKT sources, the three features of the proposed default
    # in still_effects, the virtual phone client and build 12 in the loader, the M86 evidence, tools and inputs, and the
    # tests M86 added (test_m86_*) or whose pins it corrected (test_m77, m78, m83_evidence, m84_framing, m85_framing,
    # m85_blocker_database, test_loader)
    files += sorted(p for p in (DEV / 'reports/m86-prov').rglob('*') if p.is_file())
    files += sorted(p for p in runs.glob('m86-*') if p.is_file()) + sorted(p for p in runs.glob('m86-*/run.json'))
    files += sorted((DEV / 'reports/m86_tools').glob('*.json')) + sorted((DEV / 'reports/m86_tools').glob('*.sh')) + [
              DEV / 'mod' / n for n in ('x100t_playback_film.c', 'x100t_custom_bracket.c', 'x100t_custom_bracket_fields.h',
                                        'x100t_still_effects.c', 'x100t_framing.c')] + sorted((DEV / 'experimental/m63_loader').glob('*.py'))
    # M87: phone copy, the shooting options, custom bracket page, FILM ROLL, framing styles, favorite guard and names sources and
    # menus, the M87 evidence, tools and inputs, the RAF preview fixture's results, and the tests M87 added (test_m87_*) or
    # whose pins it corrected
    files += sorted(p for p in (DEV / 'reports/m87-prov').rglob('*') if p.is_file())
    files += sorted(p for p in runs.glob('m87-*') if p.is_file() and p.stat().st_size) + sorted(p for p in runs.glob('m87-*/run.json'))
    files += sorted((DEV / 'reports/m87_tools').glob('*.json')) + sorted((DEV / 'reports/m87_tools').glob('*.sh')) + [
              DEV / 'src/x100t_dev/shooting_menu.py', DEV / 'src/x100t_dev/fx_value_extents.json', DEV / 'tests/m87_sources.py',
              DEV / 'tests/test_custom_settings.py'] + sorted((DEV / 'mod').glob('*.[chS]')) + sorted((DEV / 'tests/host').glob('*.c'))
    files += sorted((DEV / 'tests').glob('test_m[45678][0-9]_*.py')) + sorted(DEV.glob('X100T_*.json'))
    files = list(dict.fromkeys(files))
    check_inputs(files)
    # M87 pre-seal validation (classifications.py): every M87 report must use only approved evidence classifications,
    # so an invalid label stops the seal before anything is written instead of forcing a withdrawal (M85's first seal)
    from m87_tools import classifications
    problems = classifications.check_files(sorted(DEV.glob('X100T_M87_*.md')))
    if problems:
        raise SystemExit('refused before sealing, classification problems:\n' + '\n'.join(problems))
    from x100t_dev import seal_snapshot
    # Output isolation (M77, X100T_M77_REGRESSION_RECONCILIATION.md): the writer refuses inputs inside the seal or its
    # staging directory, this process's own stdout/stderr and the named outputs, and re-checks every input after
    # archiving. The caller passes its log paths, which are written outside the workspace.
    outputs = [Path(p) for p in sys.argv[1:]]
    lines = seal_snapshot.write(OUT, DEV, files, outputs=outputs)            # archived copies under objects/, manifest in the M19-M68 form
    (OUT / 'firmware.sha256').write_bytes(('%s  x100t-111 source update (53086984 bytes) -- VERIFIED fail-closed\n' % FIRMWARE_SHA).encode())
    (OUT / 'emulator.sha256').write_bytes(('%s  %s (%d bytes) -- approved fork, verified\n' % (
        emulator['sha256'], Path(emulator['path']).relative_to(DEV).as_posix(), emulator['size'])).encode())
    (OUT / 'status.txt').write_bytes(git('status', '--porcelain').encode())
    (OUT / 'state.txt').write_bytes(('jake-checkout HEAD %s\njake-checkout origin/main %s\n'
                                   % (git('rev-parse', 'HEAD').strip(), git('rev-parse', 'origin/main').strip())).encode())
    (OUT / 'submodules.txt').write_bytes(git('submodule', 'status').encode())
    import capstone
    import pytest
    (OUT / 'tools.txt').write_bytes(('Python %s\ncapstone %s\npytest %s\n'
                                   % (sys.version.split()[0], capstone.__version__, pytest.__version__)).encode())
    import json
    identity = json.loads((DEV / 'reports/m60-prov/experimental/identity.json').read_text())
    (OUT / 'experimental.sha256').write_bytes(''.join('%s  %s (%d bytes) -- M60 experimental build 3, unchanged in M87, opt-in, not approved\n' % (
        v['sha256'], k, v['bytes']) for k, v in identity['binaries'].items()).encode() + (
        'upstream %s %s\n' % (identity['upstream']['head'], identity['upstream']['date'])).encode() + (
        '%s  _native.pyd (194171904 bytes) -- experimental build 4 (M60 P1-P11 + M62 P12), unchanged in M87, opt-in, not approved\n'
        % (DEV / 'reports/m62-prov/experimental/identity-build4.sha256').read_text().split()[0]).encode() + (
        '%s  m62-p12.patch\n' % hashlib.sha256((DEV / 'reports/m62-prov/experimental/m62-p12.patch').read_bytes()).hexdigest()).encode() + (
        '%s  _native.pyd (213127168 bytes) -- experimental build 5 (FujiMod 4ecd0dcc + P12), M77, unchanged in M87, opt-in, not approved\n'
        % (DEV / 'reports/m77-prov/experimental/identity-build5.sha256').read_text().split()[0]).encode() + (
        '%s  m77-p12.patch\n' % hashlib.sha256((DEV / 'reports/m77-prov/experimental/m77-p12.patch').read_bytes()).hexdigest()).encode() +
        ''.join(line.split()[0] + '  ' + line.split()[1].lstrip('*') + ' -- M78 candidate build %s (FujiMod 4ecd0dcc + P12%s), unchanged in M87, opt-in, not approved\n'
                % (n, {'6': ' + P13', '7': ' + P14', '8': ' + P13 + P14'}[n])
                for n in '678' for line in (DEV / f'reports/m78-prov/experimental/pkg{n}.sha256').read_text().splitlines() if line.strip()).encode() +
        ''.join('%s  %s\n' % (hashlib.sha256((DEV / 'reports/m78-prov/experimental' / p).read_bytes()).hexdigest(), p)
                for p in ('m78-p13.patch', 'm78-p14.patch')).encode() +
        ''.join(line.split()[0] + '  ' + line.split()[1].lstrip('*') + ' -- M79 candidate build 9 (FujiMod main 406f443da917, '
                'unpatched), unchanged in M87, opt-in, not approved\n'
                for line in (DEV / 'reports/m79-prov/experimental/pkg9.sha256').read_text().splitlines() if line.strip()).encode() +
        ''.join(line.split()[0] + '  ' + line.split()[1].lstrip('*') + ' -- M81 experimental build 10 (FujiMod main 406f443da917 '
                '+ m81-b22.patch: session power state), unchanged in M87, opt-in, not approved\n'
                for line in (DEV / 'reports/m81-prov/experimental/pkg10.sha256').read_text().splitlines() if line.strip()).encode() +
        ''.join('%s  %s\n' % (hashlib.sha256((DEV / 'reports/m81-prov/experimental' / p).read_bytes()).hexdigest(), p)
                for p in ('m81-b22.patch', 'm81-pc-test.patch')).encode() +
        ''.join(line.split()[0] + '  ' + line.split()[1].lstrip('*') + ' -- M85 experimental build 11 (openfugaku-tools '
                + (DEV / 'reports/m85-prov/experimental/src11-revision.txt').read_text().strip()[:12]
                + ' + m85-b22.patch: session power state), unchanged in M87, opt-in, not approved\n'
                for line in (DEV / 'reports/m85-prov/experimental/pkg11.sha256').read_text().splitlines() if line.strip()).encode() +
        ''.join('%s  %s\n' % (hashlib.sha256((DEV / 'reports/m85-prov/experimental' / p).read_bytes()).hexdigest(), p)
                for p in ('m85-b22.patch', 'cargo-openh264.toml')).encode() +
        ''.join(line.split()[0] + '  ' + line.split()[1].lstrip('*') + ' -- M86 experimental build 12 (openfugaku-tools '
                + (DEV / 'reports/m86-prov/experimental/src12-revision.txt').read_text().strip()[:12]
                + ' + m86-src12.patch: session power state, virtual phone, network name), M86, unchanged in M87, opt-in, not approved\n'
                for line in (DEV / 'reports/m86-prov/experimental/pkg12.sha256').read_text().splitlines() if line.strip()).encode() +
        ('%s  m86-src12.patch\n' % hashlib.sha256((DEV / 'reports/m86-prov/experimental/m86-src12.patch').read_bytes()).hexdigest()).encode())
    print(len(lines), 'files hashed into', OUT)


if __name__ == '__main__':
    main()
