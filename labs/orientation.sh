#!/usr/bin/env bash
set -euo pipefail
image=${BUSYBOX_IMAGE:-busybox:1.37}
name="dk-orientation-$$-$RANDOM"
docker context show
uname -sm
docker version --format 'client={{.Client.Os}}/{{.Client.Arch}} daemon={{.Server.Os}}/{{.Server.Arch}}'
docker image inspect "$image" >/dev/null 2>&1 || docker pull "$image"
docker image inspect "$image" --format 'image={{.Os}}/{{.Architecture}} {{.Id}}'
( docker create --pull=never --name "$name" --network none "$image" sh -c 'printf "main PID=%s\n" "$$"; uname -sm; sleep 4; exit 7' )
trap 'docker rm -f "$name" >/dev/null' EXIT
test "$(docker inspect -f '{{.State.Status}}' "$name")" = created
docker start "$name" >/dev/null
docker exec "$name" ps
test "$(docker wait "$name")" = 7
docker logs "$name"
docker inspect -f '{{.State.Status}} exit={{.State.ExitCode}}' "$name"
docker rm "$name" >/dev/null
docker create --pull=never --name "$name" --network none "$image" sh -c 'echo recovered; exit 0' >/dev/null
docker start "$name" >/dev/null
test "$(docker wait "$name")" = 0
docker logs "$name"
docker inspect -f '{{.State.Status}} exit={{.State.ExitCode}}' "$name"
