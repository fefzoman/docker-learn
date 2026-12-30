"""A separate transaction replay fixture: payload equality is not freshness."""
import sqlite3

db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE deliveries (source TEXT, slot TEXT, amount INTEGER, PRIMARY KEY(source, slot))')

def apply(source, slot, attempt, amount):
    with db:
        result = db.execute('INSERT INTO deliveries VALUES (?, ?, ?) ON CONFLICT DO NOTHING',
                            (source, slot, amount))
        if result.rowcount:
            return 'applied'
        (prior,) = db.execute('SELECT amount FROM deliveries WHERE source=? AND slot=?',
                              (source, slot)).fetchone()
        if prior == amount:
            return 'replay'
        print(f'conflict for {source}/{slot}, attempt={attempt}')
        return 'conflict'

for i in range(10):
    assert apply('demo', f'2026-01-01T00:{i*10:02d}:00Z' if i < 6 else
                 f'2026-01-01T01:{(i-6)*10:02d}:00Z', 'first', i+1) == 'applied'
for i in range(3):
    assert apply('demo', '2026-01-01T00:00:00Z', f'retry-{i}', 1) == 'replay'
assert apply('demo', '2026-01-01T00:00:00Z', 'conflicting', 99) == 'conflict'
assert db.execute('SELECT count(*), sum(amount) FROM deliveries').fetchone() == (10, 55)
print('10 accepted keys; sum=55; 3 equal replays and 1 conflict')
