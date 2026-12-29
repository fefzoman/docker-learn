"""With Python 3.10+, C17 and loopback. No Docker needed."""
from contextlib import redirect_stderr
from http.server import HTTPServer
from http.client import HTTPConnection
from io import StringIO
from pathlib import Path
from subprocess import run
import os
import socket
import tempfile
import threading
from src.publish import publish
from src.reader import Handler
from src.verify import verify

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
        proc = run([str(checker)], input=case, capture_output=True, timeout=3)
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
            with redirect_stderr(StringIO()) as error:
                assert verify(host, '65536', checker) == 2
                assert 'invalid destination port' in error.getvalue()
        finally:
            server.shutdown()
            thread.join(3)
    print('Passed byte fixtures, atomic replacement and loopback controls')
