"""Build the offline HTML reader from the ordered lesson metadata and HTML fragments."""
from html import escape
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
# Stable ID, intensive week (+ for optional study), title, practical outcome.
ROWS = [
    ('DK01', '1', 'Hosts, VMs and containers',
     'Draw macOS, the Linux VM, the engine host and the process. Verify the active Docker context and architecture before starting anything.'),
    ('DK02', '1', 'Runtime architecture',
     'Follow the CLI request through the daemon, containerd, shim and OCI runtime. Distinguish image specification from runtime configuration.'),
    ('DK03', '1', 'Isolation',
     'Compare process IDs, mount views, network namespaces and cgroup membership using ordinary inspection. Explain which kernel is shared.'),
    ('DK04', '1', 'Container lifecycle',
     'Create, start, inspect, exec, wait and remove a lab container. Distinguish an image error, a process failure and a clean exit.'),
    ('DK05', '1', 'Images and writable layers',
     'Predict what survives a stop, restart and recreation. Interpret image history, layers, copy-on-write and the build context.'),
    ('DK06', '1', 'Dockerfile execution',
     'Build the checker. Compare exec and shell forms, ENTRYPOINT, CMD, argument overrides, WORKDIR and USER.'),
    ('DK07', '2', 'BuildKit and cache',
     'Predict invalidation after a source edit. Compare COPY order, .dockerignore and cache mounts. Keep credentials out of build inputs and image layers.'),
    ('DK08', '2', 'Multi-stage builds',
     'Separate compiler and runtime. Demonstrate what breaks when the loader or a required library is absent. Compare image contents.'),
    ('DK09', '+', 'Platform and ABI',
     'Inspect an OCI image index. Distinguish OS, CPU architecture and libc compatibility. Compare native builds and emulation when available.'),
    ('DK10', '2', 'Storage',
     'Replace a container with the same named volume. Compare a bind mount, tmpfs and writable layer. Show how a mount can obscure an image file.'),
    ('DK11', '2', 'Identity and permissions',
     'Compare host and container ownership, UID/GID, read-only mounts and a denied write. Verify a non-root fix.'),
    ('DK12', '3', 'PID 1 and signals',
     'Trace TERM, child reaping and the grace deadline. Compare exec, shell and init behavior using the C worker.'),
    ('DK13', '3', 'Resource controls',
     'Limit CPU, memory and PIDs in one disposable service. Separate throttling, memory termination and explicit stop using measured evidence.'),
    ('DK14', '4', 'Networking',
     'Trace a request through a bridge, virtual interfaces, service DNS and the receiving socket. Compare container loopback with the service name.'),
    ('DK15', '4', 'Ports and reachability',
     'Distinguish bind address, EXPOSE, internal ports and host publication. Reproduce successful DNS with a refused connection.'),
    ('DK16', '4', 'Compose',
     'Wire a reader and a verifier with isolated networking, configuration, volumes and a bounded one-shot job. Inspect the resolved configuration.'),
    ('DK17', '4', 'Health and recovery',
     'Compare startup order, health conditions and restart policies. Demonstrate valid HTTP with invalid records and prove independent recovery.'),
    ('DK18', '5', 'Troubleshooting',
     'Correlate logs, inspect, events, stats, exit status and process state. Map the evidence to Pod, Service, probe and Job behavior.'),
    ('DK19', '7', 'Registries and delivery',
     'Compare tags, manifests, image IDs and digests. Record, transport and verify an immutable candidate. Preserve a rollback target.'),
    ('DK20', '8', 'Runtime hardening and provenance',
     'Run non-root with a read-only root filesystem, minimal capabilities and explicit writable paths. Review dependencies, SBOM, scan evidence and image verification.'),
]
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
