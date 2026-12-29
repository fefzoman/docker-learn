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

def build():
    rows = [row for row in ROWS if (ROOT / 'lessons' / f'{row[0]}.html').exists()]
    weeks = sorted({row[1] for row in rows if row[1] != '+'})
    intensive = [next(row for row in rows if row[0] == id)
                 for id in ('DK04', 'DK07', 'DK12', 'DK17', 'DK18', 'DK19', 'DK20')
                 if any(row[0] == id for row in rows)]
    toc = []
    for id, week, title, _ in rows:
        if id in GROUPS or not toc:
            if toc:
                toc.append('</ul></div>')
            toc.append(f'<div class="contents-group"><h3 class="edition">{GROUPS.get(id, "Lessons")}</h3><ul>')
        toc.append(f'<li data-week="{week}"><a href="#{id}"><span>{id}</span>{escape(title)}'
                   f'<small>{"Extension" if week == "+" else "W" + week}</small></a></li>')
    if toc:
        toc.append('</ul></div>')
    options = ''.join(f'<option value="{w}">Week {w}</option>' for w in weeks)
    week_path = ''.join(f'<li>Week {r[1]} · {link(r, r[2])} → '
                        f'<a href="#{r[0]}-lab">experiment</a></li>' for r in intensive)
    chapters = []
    for i, (id, week, title, outcome) in enumerate(rows):
        previous = link(rows[i-1], '← Previous: ' + rows[i-1][0]) if i else '<a href="#home">← Course home</a>'
        following = link(rows[i+1], 'Next: ' + rows[i+1][0] + ' →') if i+1 < len(rows) else '<a href="#tracker">Review evidence →</a>'
        content = (ROOT / 'lessons' / f'{id}.html').read_text().replace('@ID@', id)
        navigation = f'<nav class="sequence" aria-label="{id} sequence">{previous}{following}</nav>'
        chapter = f'''<article class="chapter" id="{id}" data-lesson aria-labelledby="{id}-title">
<header class="chapter-heading"><p class="eyebrow">{id} / {"Extension" if week == "+" else "Week " + week}</p>
<h2 id="{id}-title">{escape(title)}</h2><p class="lede">{escape(outcome)}</p></header>
{navigation}
{content}
<footer class="footer"><a href="#tracker" data-track="{id}">Record evidence for {id}</a>{following}</footer>
</article>'''
        chapters.append(chapter)
    shell = (ROOT / 'assets/shell.html').read_text()
    for token, value in {'TOC': '\n'.join(toc), 'WEEKS': options, 'INTENSIVE': week_path,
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
