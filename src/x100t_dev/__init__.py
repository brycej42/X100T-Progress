# SPDX-License-Identifier: GPL-2.0-or-later
"""Local X100T development tools. Analysis only: nothing here writes firmware."""

# M40: every process that uses these tools runs the approved FujiMod emulator, verified by its complete SHA-256 before
# it loads; anything else fails closed (emulator_identity.py, X100T_M40_EMULATOR_IDENTITY.md).
from . import emulator_identity as _emulator_identity
# M42: complete Unicorn's code-buffer commit at the end of its reservation (code_buffer_commit.py,
# X100T_M42_NATIVE_EXCEPTIONS.md).
from . import code_buffer_commit as _code_buffer_commit

_code_buffer_commit.install(_emulator_identity.select()['path'])
