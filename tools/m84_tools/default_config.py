# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 (X100T_M84_PLAYBACK_DEFAULT.md, X100T_M84_THUMB_DEFAULT.md): after the default switch, link the default image
(no switch set) and the four named configurations, and record each image's size, headroom and SHA-256 with the list
of hook sites the installer writes (still_effects' own site tables, as its report's hook_words lists them). Build only.

  default   no X100T_THUMB, no X100T_PLAYBACK        (must equal D)
  A         X100T_THUMB=ARM  X100T_PLAYBACK=0        (M83's default, 320,700 B)
  B         X100T_THUMB=ARM  X100T_PLAYBACK=1
  C         four files       X100T_PLAYBACK=0
  D         four files       X100T_PLAYBACK=1

    python reports/m84_tools/default_config.py      (writes reports/m84-prov/defaults/configurations.json)"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)

FOUR = 'x100t_fx_recipes.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_profiles.c'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB',
         'X100T_FRAMING')
CONFIGS = {'default': {}, 'A': dict(X100T_THUMB='ARM', X100T_PLAYBACK='0'), 'B': dict(X100T_THUMB='ARM', X100T_PLAYBACK='1'),
           'C': dict(X100T_THUMB=FOUR, X100T_PLAYBACK='0'), 'D': dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1')}
INNER = r'''
import hashlib, json, sys
sys.path.insert(0, sys.argv[1])
from x100t_dev import still_effects as S
code, symbols = S.build()
groups = dict(menu=[S.COMMIT_SITE, S.TRANSLATE, S.ROW_SITE, S.VALUE_SITE, *S.ITEM_SITES, *S.SLOT_ICON_SITES,
                    *S.TAB_COUNT_SITES, *S.TAB_DRAW_SITES, S.TITLE_GRID_SITE, S.PAGE_VALUE_SITE, S.OK_POPUP_SITE,
                    S.SCREEN_GROUP_SITE],
              profiles=[S.PROFILE_COPY, *[row[2] for row in S.PROFILE_OBSERVERS]],
              settings=[S.SETTING_READ, S.SETTING_WRITE, S.SETTING_APPLY],
              playback=sorted(S.PLAYBACK_SITES) if S.PLAYBACK else [],
              raf_geometry=sorted(S.RAF_SITES) if S.RAF_GEOMETRY else [],
              framing=sorted(S.FRAMING_SITES) if S.FRAMING else [])
print(json.dumps(dict(image=len(code), headroom=327680 - len(code), sha256=hashlib.sha256(code).hexdigest(),
                      thumb_files=sorted(S.THUMB), playback=S.PLAYBACK, thumb_functions=len(symbols.thumb),
                      hook_sites={k: [hex(x) for x in v] for k, v in groups.items()},
                      hook_count=sum(len(v) for v in groups.values()))))
'''


def main():
    out = {}
    for name, extra in CONFIGS.items():
        env = {k: v for k, v in os.environ.items() if k not in CLEAN}
        env.update(extra)
        r = subprocess.run([sys.executable, '-c', INNER, str(DEV / 'src')], cwd=DEV, env=env, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f'{name}: {r.stderr[-2000:]}')
        out[name] = dict(env=extra, **json.loads(r.stdout.strip().splitlines()[-1]))
        o = out[name]
        print(f"{name:8s} {o['image']:7d} B  headroom {o['headroom']:6d}  {o['sha256'][:8]}  thumb {len(o['thumb_files'])} "
              f"playback {o['playback']}  hooks {o['hook_count']}", flush=True)
    assert out['default']['sha256'] == out['D']['sha256'], 'the default image differs from D'
    target = PROV / 'defaults' / 'configurations.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(out, indent=1).encode() + b'\n')


if __name__ == '__main__':
    main()
