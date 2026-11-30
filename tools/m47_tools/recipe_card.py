# SPDX-License-Identifier: GPL-2.0-or-later
"""M47: a recipe card written by the host recipe editor (recipe_editor.Recipe), for --recipe-card. C1 uses the M47
parameters (halation ULTRA, halation_size Large, clarity -3); C2 is an earlier-style recipe without them. The editor's
own validation and JSON serialization produce the files. Writes reports/m47-prov/recipe-card.json.

Usage: python reports/m47_tools/recipe_card.py"""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev.recipe_editor import Recipe  # noqa: E402

NEW = Recipe(name='M47 new', film_simulation='Velvia',
             effects={'halation_strength': 'Ultra', 'halation_color': 'Warm', 'halation_size': 'Large', 'clarity': -3,
                      'grain_roughness': 'Weak'})
OLD = Recipe(name='M47 old', film_simulation='Astia',
             effects={'halation_strength': 'Medium', 'halation_color': 'Red', 'color_chrome_effect': 'Strong'})


def main():
    card = {'FUJIMOD/RECIPES/NEW.JSN': NEW.dumps(), 'FUJIMOD/RECIPES/OLD.JSN': OLD.dumps(),
            'FUJIMOD/SETTINGS.JSN': json.dumps({'recipes': {'c1': 'NEW.JSN', 'c2': 'OLD.JSN'}})}
    out = DEV / 'reports/m47-prov/recipe-card.json'
    out.write_text(json.dumps(card, indent=1))
    print(json.dumps(card, indent=1))


if __name__ == '__main__':
    main()
