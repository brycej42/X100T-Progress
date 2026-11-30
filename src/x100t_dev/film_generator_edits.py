# SPDX-License-Identifier: GPL-2.0-or-later
"""Edits that give the stock film generator X100T table shapes, applied to a local copy."""

EDITS = [
    # X100T keys are [0, 0x24, ten films]: one rule row of 12 columns.
    ("    if target_keys[3:] != keys[3:]:\n",
     "    target_keys = target_keys[:12]\n    if target_keys[2:] != keys[3:]:\n"),
    ("    rules = [list(struct.unpack('<13I', fw.read(0xa6c18c+52*i, 52))) for i in range(2)]\n",
     "    stock_view = selected_stock(firmware_id)\n"
     "    rules = [list(struct.unpack('<12I', stock_view.read(stock_view.symbol('ui_film_compatibility_rules'), 48)))]\n"),
    ("    columns = 13 + len(extra)\n", "    columns = 12 + len(extra)\n"),
    # X100T has three bracket conversion slots.
    ("    for setting in range(0x19d, 0x1a3):\n", "    for setting in range(0x19d, 0x1a0):\n"),
]
