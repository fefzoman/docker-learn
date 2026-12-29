"""A content failure and a failed fetch must have different exit codes."""
from pathlib import Path
import http.client
import os
import socket
import subprocess
import sys

def verify(host, port, checker):
    try:
        number = int(port)
        if not 1 <= number <= 65535:
            raise ValueError
    except ValueError:
        print('invalid destination port', file=sys.stderr)
        return 2
    conn = http.client.HTTPConnection(host, number, timeout=3)
    try:
        conn.request('GET', '/batch')
        response = conn.getresponse()
        print('HTTP', response.status, flush=True)
        if response.status != 200:
            return 2
        body = response.read(4097)
        if len(body) > 4096:
            print('oversize response', file=sys.stderr)
            return 1
        if response.length not in (0, None):
            print('incomplete response', file=sys.stderr)
            return 2
        return subprocess.run([str(checker)], input=body, timeout=3).returncode
    except socket.gaierror as err:
        print('name resolution error:', err, file=sys.stderr)
        return 2
    except (OSError, http.client.HTTPException, subprocess.TimeoutExpired) as err:
        print('fetch or checker error:', err, file=sys.stderr)
        return 2
    finally:
        conn.close()

if __name__ == '__main__':
    sys.exit(verify(os.getenv('HOST', 'reader'), os.getenv('PORT', '8080'), Path('/lab/check')))
