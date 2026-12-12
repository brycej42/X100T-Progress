# SPDX-License-Identifier: GPL-2.0-or-later
import json, os, sys
from pathlib import Path
X = Path('<HOME>/Documents/Fuji-X100T/m59-experimental')
sys.path.insert(0, str(X / 'm77/pkg5'))
os.add_dll_directory(str(X / 'tools/llvm-mingw-20261020-ucrt-x86_64/x86_64-w64-mingw32/bin'))
os.add_dll_directory(str(Path(sys.base_prefix)))
from fujimod.emulator import Board
W = Path('<PRIVATE_CHECKOUT>')
rom = next((W / 'research/hardware').glob('ff80-bootrom-20261003*/bootrom.bin'))
b = Board.open_camera(body='x100t', firmware='1.11', firmware_files=dict(update=str(W / 'firmware/x100t/1.11/original/FPUPDATE.DAT'), boot_rom=str(rom)),
                      settings={'language': 'en'}, sd_card=dict(present=True, write_protected=False, files={}), picture='bars',
                      date='2026-10-25T09:00:00', run_to_rec=True, boot_cache=False)
spec = b.session.contact_driver_spec()
print('ACTUATORS', [a.get('id') for a in spec.get('actuators', [])])
st = b.session.control_state()
print('STATE', json.dumps(st)[:2500])
