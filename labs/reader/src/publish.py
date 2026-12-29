"""Validate a bounded fixture, then replace the visible report on one filesystem."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile


def publish(source, destination, checker):
    temporary = None
    try:
        with source.open('rb') as stream:
            body = stream.read(4097)
        if len(body) > 4096:
            print('oversize report', file=sys.stderr)
            return 1
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as staged:
            temporary = Path(staged.name)
            staged.write(body)
            staged.flush()
            os.fsync(staged.fileno())
        with temporary.open('rb') as staged:
            code = subprocess.run([str(checker)], stdin=staged, timeout=3).returncode
        if code:
            return code
        temporary.replace(destination)
        return 0
    except (OSError, subprocess.TimeoutExpired) as error:
        print('publication error:', error, file=sys.stderr)
        return 2
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('good', 'duplicate'):
        sys.exit('choose good or duplicate')
    sys.exit(publish(Path('fixtures') / (sys.argv[1] + '.txt'),
                     Path('/reports/batch.txt'), Path('/lab/check')))
