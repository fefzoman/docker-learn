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
