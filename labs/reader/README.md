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

In a working copy, reorder the three valid rows. Predict the outcome. Rerun the script, then restore the file. Next consider substituting a report from an older interval with exactly the same three IDs. The validator cannot distinguish those two files. Design a separate timestamp and source check. Preserve a transcript of the failure, the recovery and one misleading observation.

## Local fallback

With Python 3.10+, cc and loopback access, run the following in labs/reader. This independently tests bytes and the HTTP boundary. It cannot establish Compose DNS, namespace isolation or image behavior.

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
