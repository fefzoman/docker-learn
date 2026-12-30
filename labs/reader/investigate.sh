#!/usr/bin/env bash
set -euo pipefail
[[ $# == 1 && $1 = /* ]] || { echo 'usage: investigate.sh NEW_ABSOLUTE_EVIDENCE_DIRECTORY' >&2; exit 2; }
out=$1
cd "$(dirname "$0")"
docker info --format 'daemon={{.OSType}}/{{.Architecture}}'
mkdir "$out"
name="dk-case-$$-$RANDOM"
candidate="$name:a"
alternate="$name:b"
export LAB_IMAGE=$candidate
dc() { docker compose -p "$name" --profile checks "$@"; }
cleanup() {
    dc down --volumes --timeout 5
    docker image rm "$candidate" "$alternate" >/dev/null 2>&1 || true
}
trap cleanup EXIT
slot=2026-01-01T08:10:00Z
previous=2026-01-01T08:00:00Z
docker build --build-arg IMAGE_REPORT_SLOT="$slot" -t "$candidate" .
docker build -t "$alternate" .
engine_id=$(docker image inspect -f '{{.Id}}' "$candidate")
platform=$(docker image inspect -f '{{.Os}}/{{.Architecture}}' "$candidate")
describe() {
    docker image inspect -f 'engineID={{.Id}} registryRefs={{json .RepoDigests}}' "$1"
    docker image inspect --platform "$platform" -f 'selected={{.Os}}/{{.Architecture}} selectedID={{.Id}} descriptor={{json (index . "Descriptor")}}' "$1"
}
describe "$candidate" | tee "$out/intended.txt"
reader() { REPORT=$1 dc up -d --wait --wait-timeout 45 --force-recreate reader; }
publish() {
    dc run -T --no-deps --rm publisher python src/publish.py good --scheduled-utc "$1" --attempt-id case-1
}
observe() {
    dc run -T --no-deps --rm verifier python src/verify.py --expect inventory "$slot" --observe-at 2026-01-01T08:19:59Z
}
mode=volume
if (( RANDOM % 2 )); then
    publish "$previous"
else
    publish "$slot"
    export LAB_IMAGE=$alternate
    mode=good
fi
reader "$mode"
dc run -T --no-deps --rm verifier
code=0
observe > "$out/before.json" || code=$?
test "$code" = 3
grep -Fq '"delivery_verdict": "old_key"' "$out/before.json"
id=$(dc ps -q reader)
echo 'Choose a check before reading the remaining output: is the serving image wrong, or is a mount supplying old state?'
if [[ -t 0 ]]; then read -r -t 180 -p 'Name the first discriminating check (180 seconds): ' answer; fi
{
    docker inspect -f 'actual={{.Image}} health={{.State.Health.Status}} mounts={{json .Mounts}} networks={{json .NetworkSettings.Networks}}' "$id"
    describe "$(docker inspect -f '{{.Image}}' "$id")"
    docker top "$id"
    REPORT=$mode dc config
    dc exec -T reader sh -ec 'ls -ln /reports; head -n 1 /reports/batch.report
        grep " /reports " /proc/1/mountinfo
        grep -E "00000000:1F90 [[:xdigit:]]+:0000 0A" /proc/net/tcp'
    dc run -T --no-deps --rm verifier python -c 'import socket; print("reader DNS:", socket.gethostbyname("reader"))'
} | tee "$out/observations.txt"
export LAB_IMAGE=$candidate
if [[ "$mode" == volume ]]; then publish "$slot"; fi
reader "$mode"
test "$(docker inspect -f '{{.Image}}' "$(dc ps -q reader)")" = "$engine_id"
observe > "$out/compose-delivery.json"
grep -Fq '"delivery_verdict": "delivered"' "$out/compose-delivery.json"
LAB_IMAGE="$candidate" bash handoff.sh pack "$out/artifact"
tag=$(sed -n '2p' "$out/artifact/identity")
# Pack removes its temporary tag; restore that same tag only for the node handoff.
docker tag "$candidate" "$tag"
trap 'docker image rm "$tag" >/dev/null 2>&1 || true; cleanup' EXIT
LAB_IMAGE="$tag" LAB_ARCHIVE="$out/artifact/image.tar" EXPECTED_IMAGE_ID="$engine_id" \
    EVIDENCE_DIR="$out" bash minikube.sh | tee "$out/node-transcript.txt"
