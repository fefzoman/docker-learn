"""With Python 3.10+, C17 and loopback. No Docker needed."""
from datetime import timedelta
from contextlib import redirect_stderr
from http.server import HTTPServer
from http.client import HTTPConnection
from io import StringIO
from pathlib import Path
from subprocess import run
import json
import os
import socket
import tempfile
import threading
from src.publish import publish
from src.reader import Handler
from src.report import PREVIOUS, START, decode, identity, utc
from src.verify import verify, verify_delivery

os.chdir(Path(__file__).resolve().parent)
with tempfile.TemporaryDirectory() as tmp:
    checker = Path(tmp) / 'check'
    run(['cc', '-std=c17', '-Wall', '-Wextra', '-Werror', 'src/check.c', '-o', str(checker)], check=True)
    run(['cc', '-std=c17', '-Wall', '-Wextra', '-Werror', 'src/worker.c', '-o', str(Path(tmp) / 'worker')], check=True)
    good, duplicate = (Path('fixtures') / f'{name}.txt' for name in ('good', 'duplicate'))
    cases = [(b'102\n103\n101', 0), (good.read_bytes(), 0), (duplicate.read_bytes(), 1),
             (b'', 1), (b'101\n102\n', 1), (b'101\x00\n102\n103', 1),
             (b'101\n102\n103\n\n', 1), (b'101\r\n102\n103', 1)]
    for case, code in cases:
        proc = run([str(checker)], input=case, capture_output=True, timeout=10)
        assert proc.returncode == code, (case, proc.stderr)
    proc = run([str(checker)], input=duplicate.read_bytes(), capture_output=True, timeout=3)
    assert b'duplicate 102' in proc.stderr and b'missing 103' in proc.stderr
    proc = run(['sh', '-c', 'exec "$1" <&-', 'sh', str(checker)], capture_output=True, timeout=3)
    assert proc.returncode == 2 and b'input:' in proc.stderr

    dest = Path(tmp) / 'batch.txt'
    assert publish(good, dest, checker) == 0
    with dest.open('rb') as older:
        changed = Path(tmp) / 'reordered'
        changed.write_bytes(b'103\n102\n101\n')
        assert publish(changed, dest, checker) == 0
        assert older.read() == good.read_bytes()
    assert publish(duplicate, dest, checker) == 1
    assert publish(Path(tmp) / 'absent', dest, checker) == 2
    assert dest.read_bytes() == changed.read_bytes()
    assert sorted(p.name for p in Path(tmp).iterdir()) == ['batch.txt', 'check', 'reordered', 'worker']

    Handler.report_path = Path(tmp) / 'batch.report'
    previous = identity('inventory', PREVIOUS, 'attempt-1')
    current = identity('inventory', START, 'attempt-2')
    assert publish(good, Handler.report_path, checker, previous) == 0
    with Handler.report_path.open('rb') as older:
        assert publish(changed, Handler.report_path, checker, current) == 0
        assert decode(older) == (previous, good.read_bytes())
        with Handler.report_path.open('rb') as newer:
            assert decode(newer) == (current, changed.read_bytes())
    assert publish(duplicate, Handler.report_path, checker, previous) == 1

    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        host, port = server.server_address
        try:
            for mode, expected in [('good', 0), ('duplicate', 1), ('good', 0), ('absent', 2)]:
                os.environ['REPORT'] = mode
                conn = HTTPConnection(host, port, timeout=3)
                conn.request('GET', '/health')
                assert conn.getresponse().status == 200
                conn.close()
                assert verify(host, port, checker) == expected
            with socket.socket() as unused, redirect_stderr(StringIO()) as error:
                unused.bind((host, 0))
                assert verify(host, unused.getsockname()[1], checker) == 2
                assert 'Connection refused' in error.getvalue() or 'timed out' in error.getvalue(), error.getvalue()
            os.environ['REPORT'] = 'good'
            assert verify(host, port, checker) == 0
            def delivery(seconds, source='inventory', destination=port):
                return verify_delivery(host, destination, checker, (source, START),
                                       lambda: utc(START) + timedelta(seconds=seconds))

            assert verify(host, port, checker) == 0
            stale = delivery(1)
            assert stale['body_verdict'] == 'valid' and stale['delivery_verdict'] == 'old_key'
            assert delivery(1, source='other')['delivery_verdict'] == 'wrong_source'
            os.environ['REPORT'] = 'duplicate'
            assert delivery(1)['delivery_verdict'] == 'corrupt_bytes'
            os.environ['REPORT'] = 'volume'
            on_time = delivery(599)
            assert on_time == dict(schema_version=1, source='inventory', scheduled_utc=START,
                                   attempt_id='attempt-2', observed_utc='2026-01-01T08:19:59Z',
                                   body_verdict='valid', delivery_verdict='delivered')
            assert on_time == json.loads(Path('fixtures/delivery-example.json').read_text())
            assert delivery(0)['delivery_verdict'] == 'delivered'
            assert delivery(-1)['delivery_verdict'] == 'early'
            assert delivery(600)['delivery_verdict'] == 'late'
            with socket.socket() as unused:
                unused.bind((host, 0))
                failed = delivery(1, destination=unused.getsockname()[1])
                assert failed['delivery_verdict'] == 'transport_failure'
                assert failed['attempt_id'] is None and failed['observed_utc'] is None
            with redirect_stderr(StringIO()) as error:
                assert verify(host, '65536', checker) == 2
                assert 'invalid destination port' in error.getvalue()
        finally:
            server.shutdown()
            thread.join(3)
    print('Passed byte fixtures, atomic replacement and loopback controls')
