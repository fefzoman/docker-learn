"""Check the generated site’s contracts without a browser or network."""
from html.parser import HTMLParser
from pathlib import Path
from subprocess import run
import re
from urllib.parse import urlsplit
from build_site import ROOT, ROWS, build

OPTIONAL = {
    '../linux/05-linux-processes.html',
    '../C-lern/lessons/29-file-records.html',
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

def check(page):
    site = Site(page)
    expected = [f'DK{i:02}' for i in range(1, 21)]
    assert [row[0] for row in ROWS] == expected == site.lessons
    for i, id in enumerate(expected):
        assert f'{id}-lab' in site.ids and f'{id}-title' in site.ids
        assert f'data-track="{id}"' in page
        lab = (ROOT / 'lessons' / f'{id}.html').read_text()
        assert '<details' in lab and 'Evidence:' in lab and '<pre' in lab, id
        assert f'<section class="lab" aria-labelledby="{id}-lab">' in page, id
        assert f'<a href="#{id}"><span>{id}</span>' in page, id
        if i:
            assert f'href="#{expected[i-1]}">← Previous: {expected[i-1]}' in page
        if i + 1 < len(expected):
            assert f'href="#{expected[i+1]}">Next: {expected[i+1]}' in page
    assert set(ref for refs in site.refs for ref in refs) <= site.ids
    for href in set(site.urls):
        url = urlsplit(href)
        if url.scheme:
            assert url.scheme == 'https', href
            continue
        target = ROOT / url.path
        if not url.path:
            assert url.fragment in site.ids, href
        elif url.path in OPTIONAL:
            if target.is_file():
                assert re.search(r'''id=["']''' + re.escape(url.fragment) + r'''["']''',
                                 target.read_text()), href
        else:
            assert target.is_file(), href

html = (ROOT / 'index.html').read_text()
assert html == build(), 'index.html is stale: python3 tools/build_site.py'
check(html)
for changed in (html.replace('id="DK01-lab"', 'id="broken"', 1),
                html.replace('id="DK01-lab"', 'id="DK01-title"', 1)):
    try:
        check(changed)
    except AssertionError:
        pass
    else:
        raise AssertionError('broken fragment or duplicate ID went undetected')
for script in sorted((ROOT / 'labs').rglob('*.sh')):
    run(['bash', '-n', str(script)], check=True)
print('20 modules; generated content, links, navigation, negatives and shell syntax verified')
