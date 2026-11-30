# SPDX-License-Identifier: GPL-2.0-or-later
"""In-memory X100T board profile that admits bus-1 configuration mode 9.

Mode is controller register grammar: stock bfi sets bit 3 from the polarity of
the selected endpoint (table 0xaf6dbc). The catalog admits only mode 1 on bus 1,
yet lists endpoint address 10 with polarity 1. Target replies stay refused: this
changes no reply model. The catalog file is not modified.
"""
from dataclasses import replace

from emulator.boards.profile import freeze, thaw


def with_mode9(profile):
    board = thaw(profile.board)
    replies = board['service_controllers']['control_bus1']['replies']
    replies['register_modes'] = sorted({*replies['register_modes'], 9})
    replies['pwic_modes'] = sorted({*replies['pwic_modes'], 9})
    return replace(profile, board=freeze(board))
