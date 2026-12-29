#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
name="dk-evidence-$$-$RANDOM"
image="$name:lab"
dc() { LAB_IMAGE="$image" docker compose -p "$name" --profile checks "$@"; }
cleanup() {
    dc down --volumes --timeout 5
    docker image rm "$image" >/dev/null 2>&1 || true
}
trap cleanup EXIT
docker build -t "$image" .
REPORT=duplicate dc up -d --wait --wait-timeout 40 reader
id=$(dc ps -q reader)
docker inspect -f 'state={{.State.Status}} health={{.State.Health.Status}} oom={{.State.OOMKilled}}' "$id"
docker top "$id"
docker stats --no-stream "$id"
sc=0
output=$(dc run -T --no-deps --rm verifier 2>&1) || sc=$?
printf '%s\nverifier=%s\n' "$output" "$sc"
test "$sc" = 1
grep -Fxq 'HTTP 200' <<<"$output"
grep -Fxq 'duplicate 102' <<<"$output"
dc logs --no-color --tail 10 reader
docker events --since 1m --until "$(date +%s)" --filter "container=$id" --format '{{.Action}}'
REPORT=good dc up -d --wait --wait-timeout 40 --force-recreate reader
dc run -T --no-deps --rm verifier
