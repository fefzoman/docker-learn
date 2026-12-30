# Docker course upgrade ledger

The [course reader](index.html) uses lesson metadata from `tools/build_site.py`.
Start DK01 → DK04 → DK02 → DK03. Full continues through DK09; Intensive skips
DK09 and preserves the order within each week. The week index identifies the
short reading, experiment, stop and evidence for weeks 1, 2, 3, 4, 5, 7 and 8
of the wider 12-week program. Weeks 6 and 9–12 have no assigned Docker work.

| ID | Mechanism | Authored path | Changed case | Reusable evidence | Upgrade verification |
|---|---|---|---|---|---|
| DK01 | Client, daemon and Linux VM | `lessons/DK01.html` | Mac observes forwarding, not guest PIDs | Context, platform pairs, guest PID | Site; integration orientation |
| DK02 | API, task, shim and OCI launch | `lessons/DK02.html` | Created PID 0 versus running task | Image defaults, override, host PID | Site; existing experiment retained |
| DK03 | PID, mount, network and credential views | `lessons/DK03.html` | New container need not mean new user namespace | Namespace tokens and UID map | Site; focused live probe |
| DK04 | Object and process lifetimes | `lessons/DK04.html` | Same name after restart versus recreation | ID, PID, exit and marker | Site; integration orientation |
| DK05 | Lookup, copy-up and deletion | `lessons/DK05.html` | Edit then hide an inherited file | Writable diff and original after recreate | Site; focused live experiment |
| DK06 | Build graph and launch defaults | `lessons/DK06.html`, `labs/reader/Dockerfile` | Image ENV versus Compose environment | Byte contract and process argv | C tests, BuildKit check; record anchor checked |
| DK07 | Cache keys and mutable inputs | `lessons/DK07.html` | Upstream v2 while cached RUN still returns v1 | Cache trace and independent dependency version | Site; added stale dependency trace is a desk exercise |
| DK08 | ELF loader and library closure | `lessons/DK08.html` | Present binary, missing interpreter | Program header and static control | Site; focused live experiment |
| DK09 | Platform selection and ABI | `lessons/DK09.html` | Compare index/ISA/loader failures | Selected child and ELF target | Site and Full/Intensive browser test; foreign ISA not rerun |
| DK10 | Mount masking and atomic generation | `lessons/DK10.html`, `labs/reader/src/publish.py` | Old handle retains matching old metadata and body | Volume, inode-view trace, valid bytes | Local generation test and Compose suite |
| DK11 | Numeric identity and open checks | `lessons/DK11.html` | Same group cannot read a 0600 foreign-owner file | Numeric IDs, modes and mount flags | Site and Compose hardened-reader checks |
| DK12 | Signal and child ownership | `lessons/DK12.html`, `labs/reader/runtime.sh` | TERM/drain versus grace expiry | Child reap, commit and exit trace | Site, Linux anchor and integration signals |
| DK13 | Resource policy and accounting | `lessons/DK13.html`, `labs/reader/runtime.sh` | Same exit 137, distinct causes | CPU, memory and OOM event deltas | Site and integration resource limits |
| DK14 | Service DNS, bridge and socket | `lessons/DK14.html` | Reader name versus verifier loopback | DNS answer and socket destination | Site and Compose peer reachability |
| DK15 | Bind address versus publication | `lessons/DK15.html` | Self health succeeds while peer is refused | Three client paths and port mapping | Site and Compose bind failure/recovery |
| DK16 | Compose startup conditions | `lessons/DK16.html`, `labs/reader/compose.yaml` | Startup gate is not later supervision | Resolved config and one-shot exit | Compose config and integration |
| DK17 | Bytes versus keyed visibility | `lessons/DK17.html`, `labs/reader/src/verify.py` | Old key, source mismatch, duplicate, +599/+600 | 0/1/0/2/0, JSON receipt, SQL 10/55 | Fake clock, corruption/transport controls, Compose; OBS17 anchor |
| DK18 | First failed boundary | `lessons/DK18.html`, `labs/reader/investigate.sh` | Unseen stale volume versus stale image | Socket, process, settings, mount, image | Site and full live stale-image capstone |
| DK19 | Config, manifest, platform and archive | `lessons/DK19.html`, `labs/reader/handoff.sh` | Keep tested archive, reject changed receipt | Config ID, selected platform, checksums, rollback | Site, CI05–06 anchors and local checked archive import |
| DK20 | Runtime restrictions versus trust evidence | `lessons/DK20.html`, `labs/reader/minikube.sh` | Revert configuration, not a healthy image | Running image, restored configuration, Job receipt | Site, CI16 anchor, Compose and live Job rollback |

## Verification and limits

Docker Desktop on Darwin ARM64 (Linux aarch64 daemon), Compose 5.0.0,
Buildx 0.30.1 and Minikube 1.38.1. The upgrade does not claim to establish
a production scheduler, clock synchronization, continuous observations,
a registry publish, a hosted CI execution, a live vulnerability scan or
signature-policy enforcement. Local docker-save archives can have no
registry manifest reference. Keep unknowns explicit.

The Linux, Kubernetes, OBS17 and CI05/06/16 anchors were checked against
the installed siblings. The installed C checkout has a legacy name;
lesson 29's exact record anchors were read there and the generator test
uses a temporary standard `c-learn` layout. The missing-sibling case
also passes; the site never reads sibling files at build time.

Passed: `python3 tools/build_site.py`, `make verify`,
`node --check assets/course.js`, `node tools/test_browser.mjs`,
and `make docker-validate`. Chrome exercised file URLs at 1440 and 390 px,
Week 2 Resume after reload, full-route DK09, mobile keyboard disclosure,
themes and older notebook backup import/export. This was not a full
assistive-technology audit.

Live checks on the same upgrade: `make integration` passed orientation,
the Compose 0/1/0/2/0 sequence, stale-volume old-key versus valid-byte
controls, denied-write recovery, signal/drain and CPU/PID/OOM comparisons.
Focused DK03/DK05/DK08 runs confirmed single-path BusyBox namespace
inspection, inherited-file C→D→original visibility, and the actual ARM64
ELF interpreter/libc dependencies. A duplicate substituted into a temporary
copy of the valid fixture failed with duplicate 102 and missing 103. A changed
archive receipt failed before Docker import. Neither negative control modified
the original fixture or artifact.

`make minikube` passed on the corrected single-replica Recreate rollout:
the first Job returned HTTP 200 and `corrupt_bytes`, rollback restored
`REPORT=good`, and the second Job returned `delivered`. Both Pod image
IDs matched the config digest extracted from the archive; the Engine
index ID was different. Earlier runs exposed that identifier mismatch
and a failed immediate recovery under a rolling deployment. The passing
run still warned about a Docker subnet conflict and local kubectl version
skew. The archive also imported into the local CI consumer and passed its
Compose checks without rebuilding the candidate.

The final integration run also published 08:10 over the stale volume,
observed `delivered` at fixture time 08:19:59 and confirmed the same
reader container ID. A capstone retry caught a Service connection
refusal after Deployment readiness; the Job now waits on peer HTTP
health (not only DNS) before running the verifier once. That gate stays
independent of the content and key tests.

The final `bash labs/reader/investigate.sh "$PWD/incident-$$-$RANDOM"`
run passed with the stale-image variant. The exported receipts were
`old_key` → Compose `delivered` → Minikube `delivered`. The deliberate
Minikube duplicate returned `corrupt_bytes`, and reader/verifier Pod
identities both matched the archived config after rollback. The runner
removed the lab resources and retained the archive/checksums and
Compose/Minikube evidence. The stale-volume variant was proved with
the deterministic integration control, not selected by this randomized
end-to-end run.
