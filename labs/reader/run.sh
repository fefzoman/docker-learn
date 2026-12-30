#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
project="dkreader-$$-$RANDOM"
owned_image=
if [[ -z ${LAB_IMAGE:-} ]]; then
    export LAB_IMAGE="$project:lab"
    owned_image=$LAB_IMAGE
fi
dc() { docker compose --project-name "$project" --profile checks "$@"; }
cleanup() {
    dc down --volumes --timeout 5
    if [[ -n "$owned_image" ]]; then docker image rm "$owned_image" >/dev/null 2>&1 || true; fi
}
dc config --quiet
trap cleanup EXIT
if [[ -n "$owned_image" ]]; then docker build -t "$LAB_IMAGE" .; fi

expect() {
    local expected=$1 message=$2 output got=0
    shift 2
    output=$("$@" 2>&1) || got=$?
    printf '%s\nexpected=%s actual=%s\n' "$output" "$expected" "$got"
    test "$got" = "$expected" && grep -Fq -- "$message" <<<"$output"
}
reader() { REPORT=$1 BIND=${2:-0.0.0.0} dc up -d --wait --wait-timeout 45 --force-recreate reader; }
check() {
    local code=$1 message=$2
    shift 2
    expect "$code" "$message" dc run -T --no-deps --rm "$@" verifier
}

for report in good duplicate good; do
    reader "$report"
    if [[ "$report" == duplicate ]]; then
        if ! output=$(check 1 'duplicate 102'); then
            printf '%s\n' "$output" >&2
            exit 1
        fi
        printf '%s\n' "$output"
        grep -Fq 'missing 103' <<<"$output"
        grep -Fxq 'HTTP 200' <<<"$output"
    else
        check 0 complete
    fi
done
check 2 'Connection refused' -e PORT=8081
check 0 complete
check 2 'name resolution error:' -e HOST=missing-reader
reader good 127.0.0.1
check 2 'Connection refused'
reader good
check 0 complete

# Publish before the read-only consumer is recreated with the named volume.
expect 0 complete dc run -T --no-deps --rm publisher
reader volume
check 0 complete
delivery() {
    dc run -T --no-deps --rm verifier python src/verify.py --expect inventory "$1" --observe-at "${2:-2026-01-01T08:09:59Z}"
}
expect 3 '"delivery_verdict": "old_key"' delivery 2026-01-01T08:10:00Z
expect 0 '"delivery_verdict": "delivered"' delivery 2026-01-01T08:00:00Z
expect 1 'duplicate 102' dc run -T --no-deps --rm publisher python src/publish.py duplicate
reader volume
check 0 complete
live_reader=$(dc ps -q reader)
expect 0 complete dc run -T --no-deps --rm publisher python src/publish.py good --scheduled-utc 2026-01-01T08:10:00Z --attempt-id publish-2
expect 0 '"delivery_verdict": "delivered"' delivery 2026-01-01T08:10:00Z 2026-01-01T08:19:59Z
test "$(dc ps -q reader)" = "$live_reader"
expect 1 'Read-only file system' dc exec -T reader python -c "open('/reports/no-write', 'w')"
expect 1 'Read-only file system' dc exec -T reader python -c "open('/lab/no-write', 'w')"
dc exec -T reader id
dc exec -T reader sh -c 'test "$(id -u)" = 10001 && grep "^CapEff:" /proc/1/status | grep -Eq "^CapEff:[[:space:]]+0+$" &&
    grep -Eq "^NoNewPrivs:[[:space:]]+1$" /proc/1/status'
