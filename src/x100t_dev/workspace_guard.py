# SPDX-License-Identifier: GPL-2.0-or-later
"""Refuse to run anything that resolves into the reference checkout. It stays read-only."""
import importlib
from pathlib import Path
import sys

REFERENCE = Path('<PRIVATE_CHECKOUT>').resolve()


def inside(path):
    try:
        Path(path).resolve().relative_to(REFERENCE)
        return True
    except (ValueError, OSError):
        return False


def check():
    from . import stock_image
    problems = [f'ROOT {stock_image.ROOT}'] if inside(stock_image.ROOT) else []
    problems += [f'sys.path {entry}' for entry in sys.path if entry and inside(entry)]
    for name in ('fujimod', 'emulator', 'tools', 'decomp'):
        try:
            module = importlib.import_module(name)
        except ImportError:
            continue
        for location in list(getattr(module, '__path__', [])) + [getattr(module, '__file__', None) or '.']:
            if inside(location):
                problems.append(f'{name} {location}')
    problems += [f'executable {sys.executable}'] if inside(sys.executable) else []
    if problems:
        raise SystemExit('Reference checkout reachable: ' + '; '.join(problems))
    return stock_image.ROOT


if __name__ == '__main__':
    print('workspace root', check())
