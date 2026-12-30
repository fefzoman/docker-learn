#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 2 ]]; then echo 'usage: handoff.sh pack|check ABSOLUTE_DIRECTORY' >&2; exit 2; fi
dir=$2
case "$dir" in /*) ;; *) echo 'use an absolute directory' >&2; exit 2;; esac
here=$(dirname "$0")
case "$1" in
    pack)
        mkdir "$dir"
        image="dk-handoff-$$-$RANDOM:lab"
        trap 'docker image rm "$image" >/dev/null 2>&1 || true' EXIT
        if [[ -n ${LAB_IMAGE:-} ]]; then
            docker tag "$LAB_IMAGE" "$image"
        else
            docker build -t "$image" "$here"
        fi
        docker image inspect "$image" --format '{{.Id}} {{.Os}}/{{.Architecture}}' > "$dir/identity"
        printf '%s\n' "$image" >> "$dir/identity"
        docker save -o "$dir/image.tar" "$image"
        (cd "$dir"; shasum -a 256 image.tar identity > SHA256SUMS)
        ;;
    check)
        (cd "$dir"; shasum -a 256 image.tar identity | cmp - SHA256SUMS)
        { read -r id platform; read -r tag; } < "$dir/identity"
        [[ "$tag" =~ ^dk-handoff-[0-9]+-[0-9]+:lab$ && "$id" =~ ^sha256:[a-f0-9]{64}$ && "$platform" =~ ^linux/(amd64|arm64)$ ]]
        docker load -i "$dir/image.tar"
        test "$(docker image inspect "$tag" --format '{{.Id}} {{.Os}}/{{.Architecture}}')" = "$id $platform"
        LAB_IMAGE="$id" bash "$here/run.sh"
        ;;
    *) echo 'choose pack or check' >&2; exit 2;;
esac
