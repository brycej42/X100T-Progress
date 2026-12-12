# SPDX-License-Identifier: GPL-2.0-or-later
"""M78 Track A probe: boot experimental build 5 through Board.from_inputs (catalog configuration x100t-111 with its
x100t-111-browser-camera overlay), which carries the virtual MT5931 phone that Board.open_camera does not, then open
PLAYBACK MENU > WIRELESS COMMUNICATION with native keys and record the phone's fingerprint (association, DHCP, TCP).

Every network value is synthetic (reports/m77-prov/network/access-point.json); the access point and phone exist only
inside the emulator. The phone's TCP payload is libfuji's PTP/IP Init Command Request (MIT, petabyt/libfuji 41484e81,
lib/fuji.c ptpip_fuji_connect_handshake_) with a synthetic device name. Stock firmware only (no mod).

    X100T_EXPERIMENTAL_BUILD=5 python reports/m78_tools/phone_probe.py OUT_DIR [OVERLAY ...] [--no-phone]"""
import hashlib
import json
import os
import struct
import sys
import time
from pathlib import Path

X = Path(r'<HOME>\Documents\Fuji-X100T\m59-experimental')
W = Path(r'<PRIVATE_CHECKOUT>')
DEV = W / '.tools/x100t-dev'
UPDATE = W / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
ROM = next((W / 'research/hardware').glob('ff80-bootrom-20261003*/bootrom.bin'))
sys.path.insert(0, str(DEV / 'experimental/m63_loader'))
import loader  # noqa: E402
BUILD = loader.selected_build(os.environ)
if BUILD not in ('5', '6'):
    raise SystemExit('the phone needs experimental build 5 or candidate 6 (X100T_EXPERIMENTAL_BUILD=5 or 6)')
PKG_REL, NATIVE_SHA = loader.BUILDS[BUILD]
PKG = X / PKG_REL
loader.check_identity(UPDATE, PKG / 'fujimod/_native.pyd', BUILD)
sys.path.insert(0, str(PKG))
os.add_dll_directory(str(X / 'tools/llvm-mingw-20261020-ucrt-x86_64/x86_64-w64-mingw32/bin'))
os.add_dll_directory(str(Path(sys.base_prefix)))
from fujimod.emulator.board import Board  # noqa: E402

# One stock JPEG from an earlier qualification run (m62-e-jpeg), so the card the browser-camera overlay declares present
# holds a picture for the phone to list.
CARD_JPEG = X / 'm60/qual/m62-e-jpeg/DSCF0001.JPG'
CARD_FILES = {'/DCIM/100_FUJI/DSCF0001.JPG': str(CARD_JPEG)}
PHONE_MAC = [2, 0, 0, 0, 0, 2]          # locally administered, synthetic


def init_command_request(name='X100T-SYNTH-PHONE'):
    """libfuji's FujiInitPacket: length 0x52, type 1 (INIT_COMMAND_REQ), version 0x8f53e4f2, GUID, UTF-16 name."""
    encoded = name.encode('utf-16-le') + b'\0\0'
    body = struct.pack('<IIIIIII', 0x52, 1, 0x8f53e4f2, 0x5d48a5ad, 0x0b7fb287, 0xd0ded5d3, 0) + encoded
    return body + b'\0' * (0x52 - len(body))


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    phone = None if '--no-phone' in sys.argv else dict(address=PHONE_MAC, tcp=dict(port=55740, send=list(init_command_request())))
    ap = json.loads((DEV / 'reports/m77-prov/network/access-point.json').read_text())
    report = dict(build=BUILD, native_sha256=NATIVE_SHA, configuration='x100t-111',
                  access_point=ap, phone=phone, steps=[])
    t0 = time.time()
    # The x100t-111-browser-camera overlay cannot be used at this revision: it declares an audio input profile, and
    # the X100T body has no serial-audio-transmitter node to carry it ("body x100t construction needs exactly one
    # serial-audio-transmitter node", run phone-1). Its capability reply is passed directly instead.
    # Board.from_inputs connects no physical controls (only the camera builder calls emulator-controls' connect). The
    # adapter takes the builder's own compiled panel from a camera of the same build and firmware, opened and closed
    # first, and installs that wiring and contact-driver specification unchanged (control_wiring, contact_driver_spec
    # -> configure_controls, configure_contact_driver). Both are written to the report.
    donor = Board.open_camera(body='x100t', firmware='1.11', firmware_files=dict(update=str(UPDATE), boot_rom=str(ROM)),
                              settings={'language': 'en'}, run_to_rec=True, boot_cache=False)
    wiring, driver = json.loads(donor.native.control_wiring()), json.loads(donor.native.contact_driver_spec())
    donor.close()
    (out / 'wiring.json').write_text(json.dumps(wiring, indent=1))
    (out / 'contact-driver.json').write_text(json.dumps(driver, indent=1))
    report['controls'] = dict(source='Board.open_camera(x100t, 1.11) control_wiring / contact_driver_spec',
                              wiring_sha256=hashlib.sha256(json.dumps(wiring, sort_keys=True).encode()).hexdigest(),
                              driver_sha256=hashlib.sha256(json.dumps(driver, sort_keys=True).encode()).hexdigest())
    overlays = tuple(o for o in sys.argv[2:] if not o.startswith('--'))
    report['overlays'] = list(overlays)
    report['capability_reply'] = [0] * 20
    report['card_files'] = {k: dict(local=v, sha256=hashlib.sha256(Path(v).read_bytes()).hexdigest()) for k, v in CARD_FILES.items()}
    board = Board.from_inputs(configuration_id='x100t-111', overlays=overlays, update=UPDATE, boot_rom=ROM,
                              clock_seconds_2000=846234000, access_point=ap, phone=phone, capability_reply=[0] * 20,
                              card_files=CARD_FILES)

    board.native.configure_controls(json.dumps(wiring))
    board.native.configure_contact_driver(json.dumps(driver))
    report['controls']['connected'] = board.native.controls_connected()

    def save():
        (out / 'report.json').write_text(json.dumps(report, indent=1, default=str))

    def observe(label, devices=True):
        e = dict(step=label, instructions=board.instructions, ticks=board.virtual_ticks, seconds=round(time.time() - t0, 1))
        try:
            e['status'] = board.status()
        except Exception as x:
            e['status_error'] = repr(x)
        try:
            png = board.session.screenshot()
            name = f's{len(report["steps"]):02d}.png'
            (out / name).write_bytes(png)
            e['png'], e['png_sha'] = name, hashlib.sha256(png).hexdigest()
        except Exception as x:
            e['screenshot_error'] = repr(x)
        if devices:
            try:
                states = json.loads(board.native.device_state_values('exr2-sdio'))
                e['wifi'] = [s.get('network', s) if isinstance(s, dict) else s for s in states]
            except Exception as x:
                e['wifi_error'] = repr(x)
        e['failure'] = board.failure
        report['steps'].append(e)
        save()
        print(json.dumps({k: v for k, v in e.items() if k != 'wifi'}, default=str)[:300], flush=True)

    def run(m):
        board.run(int(m * 1e6))

    def press(name, hold=30):
        board.session.press(name)
        run(hold)
        board.session.release(name)
        run(60)

    try:
        while True:
            st = board.status()
            if (st.get('status') if isinstance(st, dict) else None) == 'rec' or board.instructions > 6_000_000_000:
                break
            run(50)
        observe('boot')
        press('playback_button')
        run(100)
        press('menu_ok_button')
        run(50)
        for _ in range(12):
            press('selector.down', 20)
        observe('wireless row')
        press('menu_ok_button')
        for i in range(12):
            run(150)
            observe(f'wait {i}')
    except Exception as x:
        report['error'] = f'{type(x).__name__}: {x}'
        observe('error')
    save()


if __name__ == '__main__':
    main()
