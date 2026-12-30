"""Validate a bounded fixture, then replace the visible report on one filesystem."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

if __package__:
    from .report import LIMIT, PREVIOUS, encode, identity
else:
    from report import LIMIT, PREVIOUS, encode, identity


def publish(source, destination, checker, metadata=None):
    temporary = None
    try:
        with source.open('rb') as stream:
            body = stream.read(LIMIT + 1)
        if len(body) > LIMIT:
            print('oversize report', file=sys.stderr)
            return 1
        code = subprocess.run([str(checker)], input=body, timeout=3).returncode
        if code:
            return code
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as staged:
            temporary = Path(staged.name)
            staged.write(encode(metadata, body) if metadata is not None else body)
            staged.flush()
            os.fsync(staged.fileno())
        temporary.replace(destination)
        return 0
    except (OSError, subprocess.TimeoutExpired) as error:
        print('publication error:', error, file=sys.stderr)
        return 2
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fixture', choices=('good', 'duplicate'))
    parser.add_argument('--source', default='inventory')
    parser.add_argument('--scheduled-utc', default=PREVIOUS)
    parser.add_argument('--attempt-id', default='publish-1')
    args = parser.parse_args()
    try:
        metadata = identity(args.source, args.scheduled_utc, args.attempt_id)
    except ValueError as error:
        parser.error(str(error))
    sys.exit(publish(Path('fixtures') / (args.fixture + '.txt'),
                     Path('/reports/batch.report'), Path('/lab/check'), metadata))
