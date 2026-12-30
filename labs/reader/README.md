# Lab · A healthy reader can serve the wrong report

**Time** · 45 minutes in Week 4 after the short Compose introduction. Use this as a preview earlier if Docker is available.

A buyer expects IDs 101, 102 and 103 once each. The reader has a health endpoint and a report endpoint. A separate verifier requests the report and pipes only a successful fetch into a C validator. Predict the two HTTP statuses and the verifier exit code for each row before revealing the answer.

## Prepare

From the docker-learn repository root, use a local Linux VM or Docker Desktop with Bash, Docker Engine, a Compose plugin with the wait options, and network access for the first image build. Run only against a disposable local engine. The project publishes no host ports. The script creates its own project name and removes its containers, network, volume and owned image tag on exit. Pulled bases and build cache remain available.

~~~bash
cd labs/reader
docker context show
docker compose version
docker compose --profile checks config --quiet
~~~

Inspect compose.yaml and run.sh. Find the probe path, the verifier’s DNS name and where its process exit status is checked. A healthy reader answers the first question, “Can the process serve its health endpoint?” The second question is whether it serves the right records to another container.

## Run

~~~bash
bash run.sh
~~~

<details><summary>Expected sequence and explanation</summary>

| Case | /health | /batch from verifier | Verifier |
|---|---|---|---|
| Baseline | 200 | 200 with the correct IDs | 0 |
| Duplicate | 200 | 200 with 101, 102, 102 | 1 |
| Recreated with good input | 200 | 200 with the correct IDs | 0 |
| Wrong destination port | 200 | No HTTP response | 2 |
| Corrected port | 200 | 200 with the correct IDs | 0 |

The duplicate preserves the row count. stderr should identify duplicate 102 and missing 103. In the wrong-port experiment the reader stays healthy and the client fails before content validation. Check the actual error message. An unexpected Compose failure also needs investigation even if it happens to return a numeric code you expected.

</details>

## Change one condition

In a working copy, reorder the three valid rows. Predict the outcome. Rerun the script, then restore the file. Next consider substituting a report from an older interval with exactly the same three IDs. The validator cannot distinguish those two files. Run the independent source/UTC check below; it must reject the old key even though the byte check passes. Preserve a transcript of the failure, the recovery and one misleading observation.

## Local fallback

With Python 3.10+, cc and loopback access, run the following in labs/reader. This tests bytes, the loopback HTTP boundary and the delivery rules with an injected fixture clock. It cannot establish Compose DNS, namespace isolation or image behavior.

~~~bash
python3 -B test_local.py
~~~

## Beyond the five cases

The runner then changes DNS and bind address, publishes a validated report to a
named volume, rejects a duplicate candidate and recreates the reader against the
unchanged volume. It checks the denied writes, numeric UID, capability mask and
no-new-privileges flag. All runs use disposable synthetic data.

From this directory, `bash runtime.sh signals` and `bash runtime.sh limits`
separate graceful drain, explicit stop, quota throttling, process-limit refusal
and memory termination. `bash evidence.sh` records the Compose incident trace;
`bash minikube.sh` runs the verifier as a Job with its own profile and matches
the image identity. Follow [DK19](../../index.html#DK19) for the archive
handoff. See the [acceptance ledger](../../plan.md) for actual tested versions
and limits.

## Keyed observation and CI

The default `python src/verify.py` still checks only bytes. The delivery
command accepts an independently selected source and scheduled UTC start:

~~~bash
python src/verify.py --expect inventory 2026-01-01T08:10:00Z
~~~

Run this inside a verifier container on the reader's network (`HOST=reader`
and `PORT=8080` by default). In scripted examples only,
`--observe-at 2026-01-01T08:19:59Z` injects a clock for the historical test
slot. Do not use it to measure real visibility. A receipt is JSON on stdout;
HTTP/C diagnostics go to stderr. Exit 0 means delivered, 1 invalid bytes,
2 transport/checker failure, 3 key, metadata or timing mismatch. Compare
`delivery_verdict` to distinguish failures within an exit class. `source`
and `scheduled_utc` identify the expected opportunity; a nonmatching or
unreadable generation cannot establish its attempt ID. The example is
[version 1](fixtures/delivery-example.json); the fixture stays raw.
The legacy byte verifier's exit status is not a freshness adapter: preserve
its byte result and leave observation time and delivery unknown.

`publish.py` validates the bytes and commits a single `batch.report` file
(metadata line followed by exact raw bytes). The reader opens one generation
and exposes its metadata from those same bytes' HTTP response. Existing
standalone raw fixtures remain directly usable by the C checker.

From the repository root, use the [DK18 investigation](../../index.html#DK18-case)
for the randomized stale report, archive reuse in Minikube and config rollback.
The runner keeps the evidence and archive in the new absolute directory you
supply; it deletes its own Compose objects, Minikube profile and temporary tags.
To consume the same archive on an owned isolated CI runner, use
`bash labs/reader/handoff.sh check /absolute/path/to/incident/artifact`.
The archive hash detects packaging changes, not registry identity or provenance. On Engine 29 with the containerd image store, the tag’s image ID can be the index digest. The node comparison uses the archive’s config digest and CRI, not the Engine ID.
