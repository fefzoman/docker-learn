# Implementation and acceptance ledger

**Baseline.** Senior data/platform engineer: Bash, Python, SQL and operations
experience; no Docker concepts assumed. Source of truth: the original
[CURRICULUM.md](CURRICULUM.md) IDs, titles, outcomes and week markers. No
preexisting lesson UI; preserved the checker and reader contract.
Orientation is DK01 → DK04 preview → DK02, then ID order. The intensive week
index is a selection, not an alternative dependency order.

**Acceptance.** Authored and re-reviewed in dependency order. “Live” refers to
an executed local experiment, not a learner's self-reported status. Exact next
learner action appears below. See evidence and limitations after the table.

| ID | Week | Prerequisites / first use | Evidence and representation | Acceptance | Next learner action |
|---|---|---|---|---|---|
| DK01 | 1 | Bash, local Engine; introduces daemon boundary | Topology; Darwin/ARM64 → Linux/ARM64, bad endpoint then restored | Reviewed; live | Run host check; do DK04 preview |
| DK02 | 1 | DK01 + DK04 preview; introduces task chain | Image defaults vs argv, created/running PID, failed exec then recovery | Reviewed; live client evidence | Compare config and explain the shim |
| DK03 | 1 | DK02; introduces namespaces/cgroups | Same-kernel PID, mount and network token comparison | Reviewed; live | Record repeated exec vs second container |
| DK04 | 1 | DK01; introduces object vs process lifetime | Lifecycle matrix; absent image then exits 7 → 0 | Reviewed; live | Return to DK02 or proceed to DK05 |
| DK05 | 1 | DK03–04; introduces snapshots/context | History, diff, restart retains file, recreation loses it | Reviewed; live | Recreate and identify where bytes lived |
| DK06 | 1 | DK05, C stdin | C17 checker I/O 2, duplicate 1, good 0; UID/workdir/command | Reviewed; live and local | Run all three checker inputs |
| DK07 | 2 | DK06, BuildKit; introduces cache graphs | Unchanged excluded file, invalidated source, reused dependency and cache marker | Reviewed; live | Reorder the COPY and predict reruns |
| DK08 | 2 | DK06–07; introduces loader closure | ELF interpreter, smaller runtime, scratch loader failure and static recovery | Reviewed; live | Explain ENOENT for an existing file |
| DK09 | + | DK08; introduces indexes and ABI | Registry index, no Windows child, native aarch64 and emulated x86_64 | Reviewed; live on ARM64 | Explain platform selection vs libc |
| DK10 | 2 | DK05–06; introduces independent storage lifetime | Mount obscures file; atomic FD diagram and last-good volume after recreation | Reviewed; live and local | Reject a duplicate without changing visible bytes |
| DK11 | 2 | DK10; introduces UID/GID check | Host/guest numeric owners, EACCES vs EROFS, non-root allowed path | Reviewed; live | Explain why owner cannot write read-only mount |
| DK12 | 3 | DK03–04, DK06; introduces TERM/grace/reap | Direct drain, shell and zero-deadline kills, init recovery | Reviewed; live | Predict seven-second unit under five-second grace |
| DK13 | 3 | DK03, DK12; introduces controller evidence | CPU throttling, PID refusal, memory-only recovery, 137 with/without OOM | Reviewed; live | Attribute two identical exit numbers |
| DK14 | 4 | DK03, DK06; introduces project DNS and bridge | Namespace topology; DNS succeeds, loopback refuses, name succeeds | Reviewed; live | Trace both socket destinations |
| DK15 | 4 | DK14; introduces bind vs publish | Valid DNS, refused listener, wildcard recovery, loopback host publish | Reviewed; live | Separate internal and external ports |
| DK16 | 4 | DK10, DK14–15; introduces resolved desired state | Compose validation, realized network/mounts and bounded job | Reviewed; live | Compare rendered vs realized config |
| DK17 | 4 | DK16; introduces independent freshness and idempotency | Verifier 0/1/0/2/0; separate SQL 10/55; 21 vs 22 arithmetic | Reviewed; live Compose + local SQL; freshness design only | Classify deadline misses independently |
| DK18 | 5 | DK12–17; maps evidence to orchestration | Compose logs/inspect/events/stats/top; isolated Kubernetes Job and identity | Reviewed; live Job | Collect first failing boundary and recovered result |
| DK19 | 7 | DK09, DK17–18; introduces offline artifact handoff | Changed receipt rejected before import; retained archive and image ID | Reviewed; local handoff, hosted runner not exercised | Reject corruption and verify retained candidate |
| DK20 | 8 | DK11, DK19; introduces runtime controls and artifact policy | Effective capabilities, no-new-privileges, denied/allowed writes, SPDX inventory | Reviewed; live runtime and inventory; scan example synthetic | Assemble capstone, list missing release evidence |

## Review and verification

- Learner review repaired the original missing explanation chain: observed
  process → request and task ownership → kernel views → artifact → state →
  signals/limits → socket → independent verification → release identity.
  Key negative controls distinguish CLI exit from process exit (DK04), same
  image from same state (DK05/DK10), same status from same cause (DK13/DK17),
  and matching checksum from authenticated provenance (DK19/DK20).
- Visual review inventory: DK01 ownership, DK10 open-file continuity, DK14
  separate network views use SVG. DK04 lifecycle alternatives, DK18 evidence
  mapping and capstone use tables. DK13 quota and DK17/DK19 fixed changes use
  worked numbers or named state transitions; editable inputs are not needed
  to see the boundary. For other lessons paired commands and outcomes show
  the relevant state changes without a duplicate illustration.
- References inspected locally: Linux processes and theme at `ca536db`,
  `../C-lern` records at `551fb65`, Kubernetes node/runtime at `e65ac7f`,
  SRE shell and browser progress. Side-by-side anchors were checked where
  present; remote commit/anchor availability was not verified, so there are
  no speculative pinned GitHub fallbacks. Local explanations and fixtures
  stand alone.
- Environment: Docker Engine 29.1.3 / Desktop 4.56.0, Compose
  5.0.0-desktop.1, Buildx 0.30.1-desktop.1, Minikube 1.38.1 on Darwin ARM64,
  Linux ARM64 with cgroup v2, Kubernetes v1.35.1/containerd 2.2.1, Python
  3.13.18, Apple clang 21, Node 22.24.0 and Chrome 159.0.8154.113. The image bases' pinned
  indexes include arm64 and amd64; native amd64/hosted CI was not run.
- Browser checks exercised HTML rendering, accessibility smoke checks, themes,
  chapter navigation, resume, week filter and JSON backup import/export and
  rejection at 1440 px and 390 px. Figure previews used installed Chrome with
  the course stylesheet. Full manual keyboard/screen reader traversal and
  browser storage-denial behavior were not run end to end.
- Scope boundaries: no real delivery scheduler, independent production
  freshness observer, hosted CI run, live vulnerability scan, signature
  policy execution or production deployment. Verification uses synthetic data
  and local resources. The Docker driver bootstraps a privileged node; course
  workload containers are not privileged. An earlier default-network
  Minikube attempt timed out; its profile was cleaned. Forcing a
  pre-created Docker bridge also reproduced the DNS failure in this
  environment, so the runner leaves bridge setup to the Docker driver.

### Completed checks

- `make verify`: 20 module/navigation contracts, local links and fragments,
  shell syntax, C17 checker, atomic replacement, loopback HTTP and SQL replay.
  A temporary copy of the good fixture changed to a duplicate made the
  relevant test fail; the repository fixture was untouched. Duplicate
  fragment and missing target controls failed as expected.
- `make docker-validate`: Compose config resolved; BuildKit Dockerfile check
  found no warnings. `make integration`: orientation, Compose 0/1/0/2/0 and
  specific failure causes, persistent report, runtime drain and cgroup
  limits. A focused negative check also rejected a matching message with the
  wrong status, and a matching status with the wrong message.
- Lesson-specific live runs covered DK01–DK11 and DK14–DK15. The DK18
  Compose trace and DK19 local archive/tamper/rollback path passed.
  DK20 produced a local SPDX 2.3 inventory via Scout 1.19.0. The CVE
  receipt is a fixture, not a scan result.
- HTML composition checks passed for 23 registered objects and 3 accessible
  SVGs. Chrome ran 196 checks, including five custom cases at both widths,
  with no failures. `node --check assets/course.js` passed.
- `make minikube`: final Job returned HTTP 200 and `complete`; both Pod
  image IDs matched the archive and node config ID. Earlier attempts hit
  DNS startup errors. The runner waits for CoreDNS and the Job allows up
  to 25 seconds for DNS from its own Pod before running the verifier once.
  The runner prints Pod state, Job logs and events on failure. The passing
  run still warned about a taken Docker subnet and kubectl version skew.

### Fieldnotes visual alignment

Reused the shared design stylesheet bundled with `html-compose`, matching
the Linux, C and Kubernetes references. Checked the header, numbered contents,
serif headings, terminal blocks, tables, three diagrams and lab panels
at desktop and phone widths. Chapter anchors, progress storage and backups
retain their contracts. This pass changes presentation, not the live labs.
`make verify`, the HTML/SVG checks and all 214 Chrome checks passed.
