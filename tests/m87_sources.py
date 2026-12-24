# SPDX-License-Identifier: GPL-2.0-or-later
"""The mod's sources as M86 sealed them, and today's with every M87 switch off, for tests that pin source text."""
import gzip
import re
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
RECORD = DEV / 'records/m86-end'
SWITCHES = ('X100T_PHONE_COPY', 'X100T_CUSTOM_BKT', 'X100T_FILM_ROLL', 'X100T_FRAMING_STYLE', 'X100T_SLOT_NAMES', 'X100T_FAVORITE_GUARD',
            'X100T_RAW_VIGNETTE', 'X100T_OPTIONS')


def sealed(path):
    digest = next(line.split()[0] for line in (RECORD / 'sources.sha256').read_text().splitlines() if line.split()[-1].lstrip('*').endswith(path))
    data = (RECORD / 'objects' / digest[:2] / digest).read_bytes()
    return (gzip.decompress(data) if data[:2] == b'\x1f\x8b' else data).decode().replace('\r\n', '\n')


def without(text, switches=SWITCHES):
    """The text the compiler sees of conditionals on `switches` alone when none is defined; other conditionals stay."""
    out, stack = [], []                             # stack: (ours, keeping)
    for line in text.replace('\r\n', '\n').splitlines(keepends=True):
        word = re.match(r'#\s*(ifdef|ifndef|if|else|elif|endif)\b(.*)', line)
        if word:
            kind, rest = word[1], re.sub(r'/\*.*', '', word[2]).strip()
            if kind in ('ifdef', 'ifndef', 'if'):
                names = re.findall(r'\bX100T_\w+', rest)
                ours = bool(names) and all(n in switches for n in names)
                stack.append([ours, kind == 'ifndef' if ours else True])
                if ours:
                    continue
            elif kind == 'else' and stack[-1][0]:
                stack[-1][1] = not stack[-1][1]
                continue
            elif kind == 'endif' and stack.pop()[0]:
                continue
        if all(keep for _, keep in stack):
            out.append(line)
    assert not stack
    return ''.join(out)
