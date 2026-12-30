"""Assemble the offline course from the curriculum table and lesson fragments."""
from html import escape
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]
ROWS = re.findall(r'^\| (DK\d\d) \| (\d|\+) \| (.*?) \| (.*?) \|$',
                  (ROOT / 'CURRICULUM.md').read_text(), re.M)
GROUPS = {'DK01': 'I · Process and host', 'DK05': 'II · Build and distribute',
          'DK10': 'III · State and process policy', 'DK14': 'IV · Reach and recover',
          'DK19': 'V · Verify and hand off'}

def link(row, label=None):
    return f'<a href="#{row[0]}">{escape(label or " · ".join((row[0], row[2])))}</a>'

# The short weekly stop reuses a lab; it is not the Resume order.
STOPS = {
    'DK04': ('lifecycle matrix and wait status', 'clean exit after 7', 'PID and wait trace'),
    'DK10': ('open-file diagram and volume lifetime', 'last-good after recreation', 'mount and checker result'),
    'DK12': ('TERM-to-KILL timeline', 'direct drain and forced exit', 'signal, commit and exit trace'),
    'DK17': ('half-open interval and observer key', 'old key and deadline controls', 'content trace and receipt'),
    'DK18': ('first failed boundary and artifact comparison', 'the first Compose recovery (Minikube is the extension)', 'mount, process and selected image'),
    'DK19': ('identifier types and offline transfer', 'verified rollback archive', 'platform, config ID and checksum'),
    'DK20': ('runtime controls versus provenance', 'release evidence decision', 'runtime and artifact receipts'),
}


def routes(rows):
    orientation = ('DK01', 'DK04', 'DK02', 'DK03')
    by_id = {row[0]: row for row in rows}
    full = [by_id[id] for id in orientation] + [row for row in rows if row[0] not in orientation]
    intensive = sorted((r for r in full if r[1] != '+'), key=lambda r: int(r[1]))
    return full, intensive


def sequence(rows, id):
    ids = [row[0] for row in rows]
    if id in ids:
        pos = ids.index(id)
        before, after = rows[:pos], rows[pos+1:]
    else:
        before = [row for row in rows if row[0] < id]
        after = [row for row in rows if row[0] > id]
    previous = link(before[-1], '← Previous: ' + before[-1][0]) if before else '<a href="#home">← Course home</a>'
    following = link(after[0], 'Next: ' + after[0][0] + ' →') if after else '<a href="#tracker">Review evidence →</a>'
    return previous, following


def build():
    rows = ROWS
    full, intensive = routes(rows)
    weeks = sorted({row[1] for row in intensive}, key=int)
    def item(row):
        id, week, title, _ = row
        label = 'Extension' if week == '+' else 'W' + week
        return (f'<li data-week="{week}"><a href="#{id}"><span>{id}</span>{escape(title)}'
                f'<small>{label}</small></a></li>')

    toc = []
    for row in full:
        id = row[0]
        if id in GROUPS:
            if toc:
                toc.append('</ul></div>')
            toc.append(f'<div class="contents-group"><h3 class="edition">{GROUPS[id]}</h3><ul>')
        toc.append(item(row))
    toc.append('</ul></div>')
    options = ''.join(f'<option value="{w}">Week {w}</option>' for w in weeks)
    week_path = ''.join(
        f'<li>Week {r[1]} · {link(r)}: Read <a href="#{r[0]}-focus">{STOPS[r[0]][0]}</a>; '
        f'<a href="#{r[0]}-lab">run the experiment</a> through {STOPS[r[0]][1]}. '
        f'Keep {STOPS[r[0]][2]}.</li>' for r in intensive if r[0] in STOPS)
    chapters = []
    for id, week, title, outcome in rows:
        previous, following = sequence(full, id)
        short_prev, short_next = sequence(intensive, id)
        next_links = f'<span data-route="full">{following}</span><span data-route="intensive" hidden>{short_next}</span>'
        content = (ROOT / 'lessons' / f'{id}.html').read_text().replace('@ID@', id)
        navigation = f'<nav class="sequence" aria-label="{id} sequence"><span data-route="full">{previous}</span><span data-route="intensive" hidden>{short_prev}</span>{next_links}</nav>'
        chapter = f'''<article class="chapter" id="{id}" data-lesson aria-labelledby="{id}-title">
<header class="chapter-heading"><p class="eyebrow">{id} / {"Extension" if week == "+" else "Week " + week}</p>
<h2 id="{id}-title">{escape(title)}</h2><p class="lede">{escape(outcome)}</p></header>
{navigation}
{content}
<footer class="footer"><a href="#tracker" data-track="{id}">Record evidence for {id}</a>{next_links}</footer>
</article>'''
        chapters.append(chapter)
    shell = (ROOT / 'assets/shell.html').read_text()
    for token, value in {'TOC': '\n'.join(toc), 'INTENSIVE_TOC': '\n'.join(map(item, intensive)),
                         'WEEKS': options, 'INTENSIVE': week_path,
                         'LESSONS': '\n'.join(chapters),
                         'TRACK_OPTIONS': ''.join(f'<option>{r[0]}</option>' for r in rows)}.items():
        shell = shell.replace(f'<!-- {token} -->', value)
    return shell

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    output = ROOT / 'index.html'
    if args.check:
        if not output.exists() or output.read_text() != build():
            raise SystemExit('index.html is stale: python3 tools/build_site.py')
    else:
        output.write_text(build())
