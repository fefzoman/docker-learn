"""Check record bytes alone, or independently observe an expected delivery key."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import http.client
import json
import os
import socket
import subprocess
import sys

if __package__:
    from .report import LIMIT, identity, utc
else:
    from report import LIMIT, identity, utc


def fetch(host, port, clock=None):
    try:
        number = int(port)
        if not 1 <= number <= 65535:
            raise ValueError
    except (TypeError, ValueError):
        print('invalid destination port', file=sys.stderr)
        return 2, None, None, None
    conn = http.client.HTTPConnection(host, number, timeout=3)
    try:
        conn.request('GET', '/batch')
        response = conn.getresponse()
        print('HTTP', response.status, file=sys.stderr if clock else sys.stdout, flush=True)
        if response.status != 200:
            return 2, None, None, None
        body = response.read(LIMIT + 1)
        if len(body) > LIMIT:
            print('oversize response', file=sys.stderr)
            return 1, None, None, clock() if clock else None
        if response.length not in (0, None):
            print('incomplete response', file=sys.stderr)
            return 2, None, None, None
        return 0, body, response.headers, clock() if clock else None
    except socket.gaierror as err:
        print('name resolution error:', err, file=sys.stderr)
    except (OSError, http.client.HTTPException) as err:
        print('fetch error:', err, file=sys.stderr)
    finally:
        conn.close()
    return 2, None, None, None


def check(body, checker, output=None):
    try:
        return subprocess.run([str(checker)], input=body, timeout=3, stdout=output).returncode
    except (OSError, subprocess.TimeoutExpired) as err:
        print('checker error:', err, file=sys.stderr)
        return 2


def verify(host, port, checker):
    code, body, _, _ = fetch(host, port)
    return code or check(body, checker)


def verify_delivery(host, port, checker, expected, clock):
    source, scheduled = expected
    receipt = identity(source, scheduled, 'unknown')
    receipt.update(attempt_id=None, observed_utc=None, body_verdict='unknown',
                   delivery_verdict='transport_failure')
    code, body, headers, observed = fetch(host, port, clock)
    if observed is None:
        return receipt
    observed = observed.astimezone(timezone.utc)
    receipt['observed_utc'] = observed.isoformat().replace('+00:00', 'Z')
    match = 'invalid_metadata'
    if headers is not None:
        try:
            keys = ('schema-version', 'source', 'scheduled-utc', 'attempt-id')
            version, actual_source, actual_start, attempt = [
                headers.get_all('X-Report-' + key, []) for key in keys]
            if version != ['1'] or any(len(values) != 1 for values in (actual_source, actual_start, attempt)):
                raise ValueError('missing or ambiguous metadata')
            actual = identity(actual_source[0], actual_start[0], attempt[0])
            match = ('wrong_source' if actual['source'] != source else
                     'old_key' if utc(actual['scheduled_utc']) < utc(scheduled) else
                     'future_key' if actual['scheduled_utc'] != scheduled else 'match')
            if match == 'match':
                receipt['attempt_id'] = actual['attempt_id']
        except ValueError:
            pass
    code = code or check(body, checker, sys.stderr)
    receipt['body_verdict'] = {0: 'valid', 1: 'invalid'}.get(code, 'unknown')
    start = utc(scheduled)
    receipt['delivery_verdict'] = (
        'corrupt_bytes' if code == 1 else 'checker_failure' if code else
        match if match != 'match' else 'early' if observed < start else
        'late' if observed >= start + timedelta(seconds=600) else 'delivered')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expect', nargs=2, metavar=('SOURCE', 'UTC'))
    parser.add_argument('--observe-at', help='fixture clock only; omit for real UTC')
    args = parser.parse_args()
    endpoint = os.getenv('HOST', 'reader'), os.getenv('PORT', '8080'), Path('/lab/check')
    if not args.expect:
        if args.observe_at:
            parser.error('--observe-at requires --expect')
        sys.exit(verify(*endpoint))
    try:
        fixed = utc(args.observe_at) if args.observe_at else None
        result = verify_delivery(*endpoint, args.expect, lambda: fixed or datetime.now(timezone.utc))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result))
    sys.exit({'delivered': 0, 'corrupt_bytes': 1, 'transport_failure': 2,
              'checker_failure': 2}.get(result['delivery_verdict'], 3))
