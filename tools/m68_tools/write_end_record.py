# SPDX-License-Identifier: GPL-2.0-or-later
"""M68: write records/m68-end (integrity snapshot). Refuses to overwrite an existing record directory.

Hashes (raw bytes): every top-level *.md report and standing doc; every reports/m*_tools/*.py; reports/m68-prov
recursively (M68 evidence: baseline, final regression, upstream metadata, calibration probes, integration ledger); tests/test_m4*_*.py, test_m5*_*.py and test_m6*_*.py, tests/host and conftest; the host modules hide_films_page, recipe_exif, recipe_editor,
still_effects, memory_layout, negative_model, fx_menu, card_exchange, recipe_library, recipe_browser, host_grain, emulator_identity, launch, custom_run,
film_surfaces, nested_menu_run and the package __init__; shims/sitecustomize.py and x100t-run.sh; the mod files; and the
launch records in reports/launch-log; the m68-* runs in reports/custom-run and reports/m68-* logs (run.json, JPEGs, RAFs, screenshots); the effect sources as built (adapted/taylor,
adapted/x100t/halation); the inventory updates; the NEGATIVE sources and generated table; the mod sources (settings, entry, still effects, clarity) and fx_value_extents.json. Verifies the firmware and the approved emulator's complete SHA-256 before writing.
Reads Jake's checkout with read-only git commands only (no optional locks). Offline."""
import hashlib
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OUT = DEV / 'records/m68-end'
JAKE = Path(r'<PRIVATE_CHECKOUT>')
FIRMWARE = DEV.parents[1] / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
FIRMWARE_SHA = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
MODULES = ('__init__.py', 'hide_films_page.py', 'recipe_exif.py', 'recipe_editor.py', 'still_effects.py', 'card_exchange.py',
           'recipe_library.py', 'recipe_browser.py', 'host_grain.py', 'emulator_identity.py', 'launch.py', 'custom_run.py',
           'film_surfaces.py', 'nested_menu_run.py', 'code_buffer_commit.py', 'film_menu.py', 'test_chart.py', 'fx_menu.py', 'chart_route.py', 'two_boot.py', 'power_cycle.py', 'memory_layout.py', 'film_transfer.py', 'film_processing_mod.py', 'acros_recipes.py', 'x100vi_films.py', 'film_sources.py', 'film_assets.py', 'stock_film_model.py', 'negative_model.py')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(['git', '--no-optional-locks', '-C', str(JAKE), *args], capture_output=True, text=True,
                          check=True).stdout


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
    files += sorted(p for p in (DEV / 'reports/m68-prov').rglob('*') if p.is_file())
    files += sorted((DEV / 'tests').glob('test_m[456][0-9]_*.py')) + [DEV / 'tests/conftest.py']
    files += [DEV / 'src/x100t_dev' / n for n in MODULES]
    files += [DEV / 'shims/sitecustomize.py', DEV / 'x100t-run.sh']
    files += [DEV / 'mod' / n for n in ('x100t_fx_recipes.c', 'x100t_fx_profiles.c', 'x100t_fx_settings.h')]
    runs = DEV / 'reports/custom-run'
    files += sorted(p for p in runs.glob('m68-*') if p.is_file())
    files += sorted(p for p in (DEV / 'reports').glob('m68-*') if p.is_file())
    files += sorted(runs.glob('m68-*/run.json')) + sorted(runs.glob('m68-*/*.JPG')) + sorted(runs.glob('m68-*/*.RAF'))
    files += sorted(runs.glob('m68-*/*.png')) + sorted(runs.glob('m68-*/*.bin')) + sorted(runs.glob('m68-*/packet.txt')) + sorted(runs.glob('m68-*/*.jsonl'))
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
    files = list(dict.fromkeys(files))
    OUT.mkdir(parents=True)
    lines = ['%s *./%s' % (sha(p), p.relative_to(DEV).as_posix()) for p in files]
    (OUT / 'sources.sha256').write_bytes(('\n'.join(lines) + '\n').encode())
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
    (OUT / 'experimental.sha256').write_bytes(''.join('%s  %s (%d bytes) -- M60 experimental build 3, unchanged in M68, opt-in, not approved\n' % (
        v['sha256'], k, v['bytes']) for k, v in identity['binaries'].items()).encode() + (
        'upstream %s %s\n' % (identity['upstream']['head'], identity['upstream']['date'])).encode() + (
        '%s  _native.pyd (194171904 bytes) -- experimental build 4 (M60 P1-P11 + M62 P12), unchanged in M68, opt-in, not approved\n'
        % (DEV / 'reports/m62-prov/experimental/identity-build4.sha256').read_text().split()[0]).encode() + (
        '%s  m62-p12.patch\n' % hashlib.sha256((DEV / 'reports/m62-prov/experimental/m62-p12.patch').read_bytes()).hexdigest()).encode())
    print(len(lines), 'files hashed into', OUT)


if __name__ == '__main__':
    main()
