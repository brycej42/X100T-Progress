# SPDX-License-Identifier: GPL-2.0-or-later
"""M86: the virtual phone client (experimental/m63_loader/companion_phone.py) against a small camera on this computer's
loopback, so a wrong, short or refused transfer cannot look like a whole one."""
import importlib.util
import socket
import struct
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

SOURCE = Path(__file__).resolve().parents[1] / 'experimental/m63_loader/companion_phone.py'
spec = importlib.util.spec_from_file_location('m86_companion_phone', SOURCE)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


class Camera:
    """Offers one file; `refuse_at` answers that offset with an error."""

    def __init__(self, data, refuse_at=None):
        self.data, self.refuse_at = data, refuse_at
        self.server = socket.create_server(('127.0.0.1', 0))
        self.port = self.server.getsockname()[1]
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        link, _ = self.server.accept()
        read = lambda n: b''.join(iter(lambda: link.recv(1), b'')) if n is None else self.exactly(link, n)
        try:
            read(struct.unpack('<I', read(4))[0] - 4)
            link.sendall(struct.pack('<II', 8, 2))
            while True:
                packet = read(struct.unpack('<I', read(4))[0] - 4)
                kind, code, transaction = struct.unpack('<HHI', packet[:8])
                if kind != 1:
                    continue
                args = struct.unpack(f'<{(len(packet) - 8) // 4}I', packet[8:])
                status, body = 0x2001, b''
                if code == 0x1015 and args[0] == C.EVENTS:
                    body = struct.pack('<HHI', 1, C.CAMERA_STATE, 1)
                elif code == 0x1008:
                    body = struct.pack('<III', 0, 0, len(self.data))
                elif code == 0x101b:
                    if args[1] == self.refuse_at:
                        status = 0x201f
                    else:
                        body = self.data[args[1]:args[1] + args[2]]
                if body:
                    link.sendall(struct.pack('<IHHI', 12 + len(body), 2, code, transaction) + body)
                link.sendall(struct.pack('<IHHI', 12, 3, status, transaction))
        except (OSError, EOFError):
            link.close()

    @staticmethod
    def exactly(link, n):
        out = b''
        while len(out) < n:
            piece = link.recv(n - len(out))
            if not piece:
                raise EOFError
            out += piece
        return out


def run(camera, **options):
    phone = C.Phone(camera.port, **options)
    phone.join()
    end = time.monotonic() + 10
    while not (phone.finished or phone.holding) and time.monotonic() < end:
        time.sleep(.01)
    return phone


DATA = bytes(range(256)) * 40


def test_a_whole_file_arrives_unchanged():
    phone = run(Camera(DATA), part=1000)
    assert phone.done and phone.received == [DATA] and phone.summary()['error'] is None


def test_a_refused_part_is_an_error_and_not_a_photo():
    phone = run(Camera(DATA, refuse_at=3000), part=1000)
    assert not phone.done and phone.received == [] and '0x201f' in phone.error and phone.summary()['partial'] == 3000


def test_leaving_early_is_not_a_photo():
    phone = run(Camera(DATA), part=1000, leave_after=2000)
    assert phone.left and not phone.done and phone.received == []


def test_holding_then_going_on_finishes():
    phone = run(Camera(DATA), part=1000, hold_at=2000)
    assert phone.holding and not phone.done
    phone.go_on()
    end = time.monotonic() + 10
    while not phone.finished and time.monotonic() < end:
        time.sleep(.01)
    assert phone.received == [DATA]


def test_no_camera_is_not_a_connection(monkeypatch):
    clock = iter(range(0, 10000, 100))
    monkeypatch.setattr(C.time, 'monotonic', lambda: next(clock))
    with socket.create_server(('127.0.0.1', 0)) as probe:
        port = probe.getsockname()[1]
    phone = C.Phone(port)
    phone._run()
    assert phone.error and not phone.summary()['connected'] and not phone.done


def test_the_camera_ending_the_session_is_an_error_and_not_a_hang():
    """m86-ph-larger: stock says CANNOT BE TRANSMITTED above 12,288,000 bytes and sends one short message. The first
    client died on it without recording an error, and the run waited forever."""
    server = socket.create_server(('127.0.0.1', 0))

    def camera():
        link, _ = server.accept()
        with link:
            link.recv(1 << 16)
            link.sendall(struct.pack('<II', 8, 2) + struct.pack('<Ii', 8, -1))
            link.recv(1 << 16)

    threading.Thread(target=camera, daemon=True).start()
    phone = run(SimpleNamespace(port=server.getsockname()[1]))
    assert phone.finished and not phone.done and 'ended the session' in phone.error


def test_free_ports_are_only_given_where_asked():
    placed = C.placed(C.JOINING)
    assert placed['bridge'][0]['host_port'] != 0 and C.JOINING['bridge'][0]['host_port'] == 0
    assert C.placed(dict(bridge=[dict(host_port=5, camera_port=1)]))['bridge'][0]['host_port'] == 5


@pytest.mark.parametrize('size', [12_287_000, 12_289_000])
def test_the_synthetic_photos_straddle_stock_s_limit(size):
    path = SOURCE.parents[2] / f'reports/m86-prov/phone/size-{size}.JPG'
    if not path.exists():
        pytest.skip('not generated')
    data = path.read_bytes()
    assert len(data) == size and data[:2] == b'\xff\xd8' and data[-2:] == C.END and (size > 12_288_000) == (size == 12_289_000)
