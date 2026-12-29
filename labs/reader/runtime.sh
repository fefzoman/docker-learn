#!/usr/bin/env bash
set -euo pipefail
mode=${1:-}
case "$mode" in signals|limits) ;; *) echo 'usage: runtime.sh signals|limits' >&2; exit 2;; esac
cd "$(dirname "$0")"
name="dk-runtime-$$-$RANDOM"
owned_image=
if [[ -z ${LAB_IMAGE:-} ]]; then
    export LAB_IMAGE="$name:lab"
    owned_image=$LAB_IMAGE
fi
cleanup() {
    docker rm -f "$name" >/dev/null 2>&1 || true
    if [[ -n "$owned_image" ]]; then docker image rm "$owned_image" >/dev/null 2>&1 || true; fi
}
trap cleanup EXIT
if [[ -n "$owned_image" ]]; then docker build -t "$LAB_IMAGE" .; fi
start() {
    docker run --name "$name" -d --network none --read-only --cap-drop ALL \
        --security-opt no-new-privileges --memory "${MEMORY:-64m}" --memory-swap "${MEMORY:-64m}" \
        --pids-limit 12 --cpus .25 "$@" >/dev/null
}
reset() { docker rm "$name" >/dev/null; }
report() { docker inspect -f 'exit={{.State.ExitCode}} oom={{.State.OOMKilled}}' "$name"; }
ready() {
    for ((i=0; i<40; i++)); do
        if docker logs "$name" 2>&1 | grep -q "^$1"; then return; fi
        sleep .1
    done
    docker logs "$name"
    return 1
}
if [[ "$mode" == signals ]]; then
    start "$LAB_IMAGE" ./worker
    ready begin
    docker stop -t 5 "$name" >/dev/null
    log=$(docker logs "$name" 2>&1)
    printf '%s\n' "$log"
    grep -Fq 'child reaped' <<<"$log"
    grep -Fxq 'drained after TERM' <<<"$log"
    test "$(report)" = 'exit=0 oom=false'
    reset

    start "$LAB_IMAGE" sh -c 'echo shell-ready; ./worker & wait'
    ready begin
    docker stop -t 5 "$name" >/dev/null
    report
    test "$(report)" = 'exit=137 oom=false'
    reset

    start "$LAB_IMAGE" ./worker
    ready begin
    docker stop -t 0 "$name" >/dev/null
    test "$(report)" = 'exit=137 oom=false'
    reset

    start --init "$LAB_IMAGE" ./worker
    ready begin
    docker stop -t 5 "$name" >/dev/null
    docker logs "$name" 2>&1 | grep -Fx 'drained after TERM'
    test "$(report)" = 'exit=0 oom=false'
else
    test "$(docker info --format '{{.CgroupVersion}}')" = 2 || { echo 'cgroup v2 required'; exit 2; }
    start "$LAB_IMAGE" python -u -c '
import time
end = time.monotonic() + 6
print(open("/sys/fs/cgroup/cpu.max").read().strip())
while time.monotonic() < end:
    pass
print(open("/sys/fs/cgroup/cpu.stat").read(), end="")
'
    test "$(docker wait "$name")" = 0
    log=$(docker logs "$name")
    printf '%s\n' "$log"
    grep -Eq '^nr_throttled [1-9][0-9]*$' <<<"$log"
    reset

    start "$LAB_IMAGE" python -u -c '
import errno, subprocess
children = []
try:
    for _ in range(20):
        children.append(subprocess.Popen(["sleep", "5"]))
except OSError as error:
    assert error.errno == errno.EAGAIN, error
    print("PID cap refused another task")
else:
    raise SystemExit("unexpectedly created all children")
finally:
    for child in children:
        child.terminate()
        child.wait(timeout=6)
'
    test "$(docker wait "$name")" = 0
    docker logs "$name" | grep -Fx 'PID cap refused another task'
    reset

    allocation='x = bytearray(96 * 1024 * 1024); print(len(x), flush=True)'
    start "$LAB_IMAGE" python -c "$allocation"
    test "$(docker wait "$name")" = 137
    test "$(report)" = 'exit=137 oom=true'
    report
    reset

    MEMORY=160m start "$LAB_IMAGE" python -c "$allocation"
    test "$(docker wait "$name")" = 0
    docker logs "$name" | grep -Fx 100663296
    reset

    start "$LAB_IMAGE" python -u -c 'import time; print("ready"); time.sleep(15)'
    ready ready
    docker stop -t 0 "$name" >/dev/null
    test "$(report)" = 'exit=137 oom=false'
    report
fi
