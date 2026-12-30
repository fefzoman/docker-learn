# Docker / Fieldnotes

Open [index.html](index.html) in a browser, then [DK01](index.html#DK01). Do the
[DK04 preview](index.html#DK04), return to [DK02](index.html#DK02), then [DK03](index.html#DK03). After that, follow the numbered course. No server, Docker, or sibling repositories are needed to
read the site. Select **Intensive** in Course contents for week-ordered Resume/Next and the short weekly stops. **Full** also includes DK09. Progress and bookmarks work across both routes.

**Labs:** Bash, Python 3.10+, C17 compiler, and an owned disposable Linux Docker
engine (Docker Desktop on Apple Silicon is supported). Check the context and
daemon platform first. For Docker labs also use Buildx and a current Compose
plugin with `up --wait`; registry access supplies public base images. The
first exercise uses only BusyBox. DK13 needs cgroup v2; the optional DK18
Kubernetes exercise needs Minikube, a Docker driver and a fresh bounded node.
Tools use only synthetic data. Never point them at a remote/shared engine or a
shared cluster. Teaching workloads do not use privileged mode, the Docker
socket or host networking. The port lesson publishes only on loopback. The
opt-in Docker-driver Minikube lab provisions a privileged node as local
infrastructure, not privileged application Pods.

| Command from the repository root | Scope |
|---|---|
| `python3 tools/build_site.py` | Regenerate offline site from curriculum and fragments |
| `make verify` | Generated freshness, curriculum links/IDs, shell syntax, C checker, loopback, publication and SQL replay; no Docker |
| `make docker-validate` | Dockerfile build checks and resolved Compose config |
| `make integration` | Orientation, hardened Compose failure/recovery and both runtime experiments |
| `make minikube` | Dedicated Docker-driver/containerd profile, loaded image, configuration rollback and keyed verification Job |
| `bash labs/reader/investigate.sh "$PWD/incident-$$-$RANDOM"` | Unseen Compose fault → same candidate archive → Minikube rollback → CI evidence |
| `node tools/test_browser.mjs` | Optional file:// Chrome regression at desktop and mobile sizes; set CHROME to its executable if needed |

See [reader lab](labs/reader/README.md) for lab-specific evidence,
[plan.md](plan.md) for acceptance and tested versions, and
[CURRICULUM.md](CURRICULUM.md) for the unmodified scope. Engines can retain pulled
bases and build cache. The optional offline archive check imports its own
tag; retain it for rollback or remove just that tag. Export notebook progress
before moving the course file; browser storage behavior for local files varies.

The visual design follows the Fieldnotes sites in the sibling Linux, C,
Kubernetes and SRE courses. The stylesheet is local; reading does not depend
on those checkouts.
