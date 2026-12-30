"""Check the generated site’s contracts without a browser or network."""
from html.parser import HTMLParser
from pathlib import Path
from subprocess import run
import re
from urllib.parse import urlsplit
from build_site import ROOT, ROWS, build, routes, sequence
from tempfile import TemporaryDirectory

OPTIONAL = {
    '../linux/05-linux-processes.html',
    '../c-learn/lessons/29-file-records.html',
    '../observability-learn/index.html',
    '../cicd-learn/index.html',
    '../k8s-learn/modules/control-loop/linux-and-containers/index.html',
}

class Site(HTMLParser):
    def __init__(self, page):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.urls = []
        self.sources = set()
        self.lessons = []
        self.refs = []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if id := fields.get('id'):
            assert id not in self.ids, f'duplicate ID: {id}'
            self.ids.add(id)
        if source := fields.get('data-source'):
            assert source not in self.sources, f'duplicate object: {source}'
            self.sources.add(source)
        if tag == 'article' and 'data-lesson' in fields:
            self.lessons.append(fields['id'])
        self.urls.extend(fields[k] for k in ('href', 'src') if fields.get(k))
        self.refs.extend(fields[k].split() for k in ('aria-labelledby', 'aria-controls') if fields.get(k))

def check(page, root=ROOT):
    site = Site(page)
    expected = [f'DK{i:02}' for i in range(1, 21)]
    assert [row[0] for row in ROWS] == expected == site.lessons
    for id in expected:
        assert f'{id}-lab' in site.ids and f'{id}-title' in site.ids
        assert f'data-track="{id}"' in page
        lab = (ROOT / 'lessons' / f'{id}.html').read_text()
        assert '<details' in lab and 'Evidence:' in lab and '<pre' in lab, id
        assert f'<section class="lab" aria-labelledby="{id}-lab">' in page, id
        assert f'<a href="#{id}"><span>{id}</span>' in page, id
        chapter = page.split(f'id="{id}" data-lesson', 1)[1].split('</article>', 1)[0]
        for mode, route in zip(('full', 'intensive'), routes(ROWS)):
            previous, following = sequence(route, id)
            assert f'data-route="{mode}"' in chapter
            assert previous in chapter and following in chapter
    assert set(ref for refs in site.refs for ref in refs) <= site.ids
    for href in set(site.urls):
        url = urlsplit(href)
        if url.scheme:
            assert url.scheme == 'https', href
            continue
        target = root / url.path
        if not url.path:
            assert url.fragment in site.ids, href
        elif not target.is_file():
            assert url.path in OPTIONAL, href
        elif url.fragment:
            assert re.search(r'''id=["']''' + re.escape(url.fragment) + r'''["']''',
                             target.read_text()), href

html = (ROOT / 'index.html').read_text()
assert html == build(), 'index.html is stale: python3 tools/build_site.py'
check(html)
full, intensive = routes(ROWS)
assert [row[0] for row in full[:4]] == ['DK01', 'DK04', 'DK02', 'DK03']
assert [row[0] for row in intensive if row[0] in ('DK08', 'DK09', 'DK10')] == ['DK08', 'DK10']
assert 'href="#DK09"' in sequence(full, 'DK08')[1]
assert 'href="#DK10"' in sequence(intensive, 'DK08')[1]
assert '../C-lern/' not in html

with TemporaryDirectory() as temp:
    root = Path(temp) / 'docker-learn'
    root.mkdir()
    for name in ('assets', 'labs', 'README.md'):
        (root / name).symlink_to(ROOT / name)
    check(html, root)  # No siblings.
    record = root / '../c-learn/lessons/29-file-records.html'
    record.parent.mkdir(parents=True)
    available = next((path for path in (
        ROOT / '../c-learn/lessons/29-file-records.html',
        ROOT / '../C-lern/lessons/29-file-records.html') if path.is_file()), None)
    record.write_text(available.read_text() if available else '<section id="record-trace"></section>')
    check(html, root)  # Standard clone name with exact case-sensitive fragment.
    record.write_text('<section id="Record-trace"></section>')
    try:
        check(html, root)
    except AssertionError as error:
        assert '29-file-records.html#record-trace' in str(error), error
    else:
        raise AssertionError('installed sibling anchor case mismatch went undetected')
for changed in (html.replace('id="DK01-lab"', 'id="broken"', 1),
                html.replace('id="DK01-lab"', 'id="DK01-title"', 1)):
    try:
        check(changed)
    except AssertionError:
        pass
    else:
        raise AssertionError('broken fragment or duplicate ID went undetected')
scripts = sorted((ROOT / 'labs').rglob('*.sh'))
run(['bash', '-ec', 'for script; do bash -n "$script"; done', 'syntax', *map(str, scripts)], check=True)
print('20 modules; generated content, links, navigation, negatives and shell syntax verified')
