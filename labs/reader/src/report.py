"""Wire metadata for one synthetic report; the record bytes remain separate."""
from datetime import datetime
import json
import re

LIMIT = 4096
START = '2026-01-01T08:10:00Z'
PREVIOUS = '2026-01-01T08:00:00Z'


def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', value, re.ASCII):
        raise ValueError('expected UTC seconds ending in Z')
    return datetime.fromisoformat(value[:-1] + '+00:00')


def identity(source, scheduled_utc, attempt_id):
    for value in (source, attempt_id):
        if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9_.-]{1,64}', value):
            raise ValueError('invalid source or attempt ID')
    utc(scheduled_utc)
    return dict(schema_version=1, source=source, scheduled_utc=scheduled_utc, attempt_id=attempt_id)


def encode(metadata, body):
    return json.dumps(metadata, separators=(',', ':')).encode('ascii') + b'\n' + body


def decode(stream):
    header = stream.readline(512)
    if not header.endswith(b'\n'):
        raise ValueError('invalid generation header')
    record = json.loads(header)
    if not isinstance(record, dict):
        raise ValueError('invalid generation metadata')
    if type(record.get('schema_version')) is not int or record['schema_version'] != 1:
        raise ValueError('unsupported generation schema')
    metadata = identity(*(record.get(key) for key in ('source', 'scheduled_utc', 'attempt_id')))
    return metadata, stream.read(LIMIT + 1)
