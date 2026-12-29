Implement a complete, independent English course in the current docker-learn repository. Work directly in this checkout. The curriculum below is the scope. Create the lessons, exercises, runnable supporting files, tests and learning site. A curriculum alone, a plan or a collection of links is insufficient.

## Learner and teaching model

I am a Senior Data/Platform Engineer studying SRE. Assume professional experience with Python, SQL, data pipelines and cloud operations, but teach the mechanisms of this discipline from first principles through production trade-offs. Use Python, Bash, SQL and C where suitable. Exclude Go as a learning dependency. An existing tool written in Go is fine. I prefer long, coherent explanations and mixed study. Avoid a gallery of disconnected cards, tiny lessons and unexplained command lists.

## Subject-specific requirements

Begin with DK01 and DK04 as a runnable orientation, then connect DK02–03 to the observed process. Explain client machine versus daemon host versus VM and keep Minikube’s node runtime distinct from the Docker driver. For the first exercise use a tiny prebuilt disposable container before requiring a compiler. Preserve and extend labs/reader if present. Otherwise create it with a multi-stage C17 build, non-root Python reader serving /health and /batch on 8080, a separate verifier, fixtures, Compose file, an isolated runner and loopback tests. Require verifier results 0, 1, 0, 2, 0 for good, duplicate, recovered, wrong port and recovered. Assert specific error causes as well as exit codes. Extend the project with atomic publication on a named volume, graceful termination under a bounded workload, controlled CPU and memory limits, a dedicated Minikube Job and an immutable CI handoff. Include Dockerfile and Compose validation plus a real local integration command. Avoid privileged mode, host network, the Docker socket inside containers and global cleanup. Never label the starter alone a finished course.

## Inspect before editing

1. Confirm the repository and inspect its instructions, status, existing curriculum, docs, tests, website and uncommitted work. Preserve unrelated work and existing stable links. If the directory has an unexpected name, check the project identity before writing. Work solely here. Do not push, publish, change sibling files or use paid services.
2. Read available sibling courses in the same parent directory. Inspect linux/assets/design-system.css, linux/assets/theme.js, linux/05-linux-processes.html, c-learn/lessons/29-file-records.html, k8s-learn/modules/control-loop/linux-and-containers/index.html and sre-learn/assets/shell.html plus its progress behavior. These are references for visual style, teaching depth, labs and navigation. Verify paths against the actual checkout. If unavailable, use the design description below and continue independently. Respect file licenses and attribution.
3. Preserve every module ID, subject, practical outcome and week marker below in CURRICULUM.md. If an existing curriculum differs, reconcile additively and document the mapping. Write a compact plan.md with one row per module, prerequisites, evidence, status and next action. Then begin implementation in this run.

## Reader and content

- Use a static index.html with local assets and durable chapter URLs. Follow the existing Fieldnotes look with warm paper, green links, restrained orange labels, generous spacing, readable serif headings, sans-serif body text, accessible light/dark themes and a mobile contents menu. No CDN, external font dependency or mandatory web server. Use a narrow reading column and horizontal scrolling for wide code and tables.
- Show one clear curriculum, grouped by conceptual progression. Provide Start, Resume, Previous, Next, a week filter or index, and the exact next task. Separate full-course order from the intensive path. The plus-marked topics are fully authored lessons available for later study. Keep one tracker for notes, completion and lab status, with namespaced browser storage, validated JSON import/export and a fallback if storage fails. Never award a live pass for a simulation.
- Treat each ID as a substantial chapter or a clearly anchored section of a coherent chapter. Use one authoring source for each fact and generate navigation and indexes from stable IDs. Keep theory, worked example, exercise, recovery and assessment together. No repeated filler, empty pages, unimplemented buttons or forced external reading.
- Begin with a concrete question and connect the prior result to the new problem. Define terms, explain why the mechanism exists, trace its state changes and boundaries, and show a counterexample that defeats a tempting explanation. Work a numerical or state-transition example completely. Explicitly interpret evidence and distinguish assumptions from observations. Use locally rendered, labeled SVG diagrams when they clarify structure, timing or ownership. Include accessible captions and text equivalents.
- Give each lesson an independently usable lab or focused experiment. Supply exact working directory, prerequisites, inputs, time estimate, prediction, commands, expected output with variable fields explained, one controlled failure, a falsifying observation, repair, verification and scoped cleanup. Provide the files referenced in commands. End with a short transfer problem on changed inputs, a hidden worked answer, an evidence checklist and a clear transition. Use explanatory prose for mechanisms and tables for comparisons.
- Link to the exact relevant sections of sibling repos at the point of use. Provide relative links for side-by-side clones and pinned GitHub fallbacks only when paths, anchors and commits were verified. An absent dependency must not break the local course. Give a short local explanation or fixture and record unresolved links in the authoring tracker. Cite official documentation beside version-sensitive claims. Record tested versions and distinguish illustrative output from an actual run.

## Shared project

Use one ten-minute data delivery service. One opportunity is the pair (source, scheduled UTC interval). A retry retains its key and gains an attempt ID. A good delivery is independently visible and correct strictly before the next interval. The small file contains exactly 101, 102 and 103, one per line in any order. A successful command or HTTP response can still deliver a duplicate or a stale result. File checks alone cannot prove interval freshness. For transactional replay use ten distinct keys with amounts 1 through 10 totaling 55, three identical retries, and an explicit conflicting retry. Keep this separate from the three-record file. Where relevant use a 99.5% objective over 4,320 intervals and explain the 21-versus-22 boundary. Use these conventions where they illuminate the subject. Create local synthetic fixtures so a learner can work without another repository.

## Delivery and verification

- Start with a complete vertical slice of the first substantive chapter, working navigation and one tested failure/recovery exercise. Inspect it, then continue through every module. Maintain plan.md as you work. For a hard execution limit, finish the current coherent unit, label unverified work accurately and record the next exact task. Do not require approval between modules. Never claim unfinished content is complete.
- Add README.md with the shortest path to the first lesson, prerequisites, scope, lab setup and verification. Provide make verify for local, deterministic checks and separate explicit opt-in integration tests. Test curriculum coverage, unique URLs, links and fragments, asset existence, fixtures, negative controls and navigation. Run applicable linters, tests and builds. If a browser is available, verify desktop and mobile, both themes, keyboard navigation, resume, export/import and direct links. Check that changing one answer or fixture makes the relevant test fail.
- Run live labs only against owned, isolated disposable resources. Use fake credentials and synthetic data, bound resource use and timeouts, and clean only lab-created resources. Never prune the host, use shared clusters, expose secrets, change live cloud infrastructure or send real alerts. If a dependency is unavailable, run independent checks and record precisely what was blocked. Distinguish authored, statically checked, simulated and live verified.
- Finish with the paths to open, a coverage table, commands run and outcomes, outstanding gaps and the next lesson. A chapter passes editorial review only if someone can explain the mechanism, predict a changed case, run the exercise and verify recovery without guessing a missing step.

## Authoritative curriculum for this course

# Docker and container engineering

**docker-learn · Month 1 foundation with Month 2 extensions · 20 modules · Target depth 5/5**

Build a disposable Compose application and explain its processes, filesystem, memory, network and exit status from Linux evidence. Carry the same image contract into Kubernetes and CI.

**Prerequisites** · A Linux VM, Bash, a working Docker Engine and Compose plugin. Use the Linux and C readings alongside this course. Include Apple Silicon and ARM64 checks. A local browser must be able to read the lessons independently of Docker.

**Tools** · Docker CLI, BuildKit, Buildx, Compose, C17, Python, curl, procps, iproute2 and a local test registry or offline archive.

The complete course runs in ID order. Week tags select a short exercise inside the existing SRE plan. A plus sign marks a deeper exercise.

| ID | Week | Topic | Practical outcome |
|---|---|---|---|
| DK01 | 1 | Hosts, VMs and containers | Draw macOS, the Linux VM, the engine host and the process. Verify the active Docker context and architecture before starting anything. |
| DK02 | 1 | Runtime architecture | Follow the CLI request through the daemon, containerd, shim and OCI runtime. Distinguish image specification from runtime configuration. |
| DK03 | 1 | Isolation | Compare process IDs, mount views, network namespaces and cgroup membership using ordinary inspection. Explain which kernel is shared. |
| DK04 | 1 | Container lifecycle | Create, start, inspect, exec, wait and remove a lab container. Distinguish an image error, a process failure and a clean exit. |
| DK05 | 1 | Images and writable layers | Predict what survives a stop, restart and recreation. Interpret image history, layers, copy-on-write and the build context. |
| DK06 | 1 | Dockerfile execution | Build the checker. Compare exec and shell forms, ENTRYPOINT, CMD, argument overrides, WORKDIR and USER. |
| DK07 | 2 | BuildKit and cache | Predict invalidation after a source edit. Compare COPY order, .dockerignore and cache mounts. Keep credentials out of build inputs and image layers. |
| DK08 | 2 | Multi-stage builds | Separate compiler and runtime. Demonstrate what breaks when the loader or a required library is absent. Compare image contents. |
| DK09 | + | Platform and ABI | Inspect an OCI image index. Distinguish OS, CPU architecture and libc compatibility. Compare native builds and emulation when available. |
| DK10 | 2 | Storage | Replace a container with the same named volume. Compare a bind mount, tmpfs and writable layer. Show how a mount can obscure an image file. |
| DK11 | 2 | Identity and permissions | Compare host and container ownership, UID/GID, read-only mounts and a denied write. Verify a non-root fix. |
| DK12 | 3 | PID 1 and signals | Trace TERM, child reaping and the grace deadline. Compare exec, shell and init behavior using the C worker. |
| DK13 | 3 | Resource controls | Limit CPU, memory and PIDs in one disposable service. Separate throttling, memory termination and explicit stop using measured evidence. |
| DK14 | 4 | Networking | Trace a request through a bridge, virtual interfaces, service DNS and the receiving socket. Compare container loopback with the service name. |
| DK15 | 4 | Ports and reachability | Distinguish bind address, EXPOSE, internal ports and host publication. Reproduce successful DNS with a refused connection. |
| DK16 | 4 | Compose | Wire a reader and a verifier with isolated networking, configuration, volumes and a bounded one-shot job. Inspect the resolved configuration. |
| DK17 | 4 | Health and recovery | Compare startup order, health conditions and restart policies. Demonstrate valid HTTP with invalid records and prove independent recovery. |
| DK18 | 5 | Troubleshooting | Correlate logs, inspect, events, stats, exit status and process state. Map the evidence to Pod, Service, probe and Job behavior. |
| DK19 | 7 | Registries and delivery | Compare tags, manifests, image IDs and digests. Record, transport and verify an immutable candidate. Preserve a rollback target. |
| DK20 | 8 | Runtime hardening and provenance | Run non-root with a read-only root filesystem, minimal capabilities and explicit writable paths. Review dependencies, SBOM, scan evidence and image verification. |

## Integrated project · The green service with the wrong report

A reader serves a three-record file. A separate verifier must distinguish an unavailable endpoint from corrupt content, even when the reader is healthy. Start with the included reader lab or implement an equivalent local fixture. Extend it through the course.

| Stage | Build and prove |
|---|---|
| 1 · Image | Make a reproducible C checker build. Observe exit 0 for 101, 102, 103 in any order, 1 for duplicate or missing records, and 2 for an I/O failure. |
| 2 · State | Stage a validated replacement on a named volume. Reject a duplicate and prove the last verified result survives container recreation. |
| 3 · Runtime | Stop a worker during a unit, then vary only one resource limit. Prove which event ended the process. |
| 4 · Network | Deploy a reader and verifier through Compose. Break a service name, port and payload independently. Restore the baseline after each. |
| 5 · Handoff | Record architecture and image identity, load the image into a disposable Minikube profile, run a Job and reuse the same content check in CI. |

**Pass criteria** · Rebuild from a clean checkout. Produce a control and recovery trace, identify the first failed boundary for each fault, distinguish health from content and freshness, and verify the deployed image. Record unsupported checks honestly. An HTTP success or a passing health check alone cannot establish delivery.
