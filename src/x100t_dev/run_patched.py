# SPDX-License-Identifier: GPL-2.0-or-later
"""Run a stock generator script from a patched local source, keeping its original path."""
import runpy
import sys
from pathlib import Path

source = Path(sys.argv[1])
original = Path(sys.argv[2])
sys.argv = [str(original), *sys.argv[3:]]
sys.path.insert(0, str(original.parent))
code = compile(source.read_text(encoding='utf-8'), str(original), 'exec')
exec(code, {'__name__': '__main__', '__file__': str(original), '__builtins__': __builtins__})
