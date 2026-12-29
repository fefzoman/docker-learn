#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
profile="dk-reader-$$-$RANDOM"
image="$profile:lab"
temp=$(mktemp -d)
export KUBECONFIG="$temp/kubeconfig"
touch "$KUBECONFIG"
cleanup() {
    minikube -p "$profile" delete
    docker image rm "$image" >/dev/null 2>&1 || true
    rm -f "$temp/kubeconfig" "$temp/image.tar"
    rmdir "$temp"
}
trap cleanup EXIT
docker build -t "$image" .
docker image inspect "$image" --format 'candidate={{.Id}} architecture={{.Architecture}}'
minikube -p "$profile" start --driver=docker --container-runtime=containerd \
    --listen-address=127.0.0.1 --disable-driver-mounts --auto-update-drivers=false \
    --cpus=2 --memory=2200 --wait-timeout=120s
docker save -o "$temp/image.tar" "$image"
config=$(python3 -c '
import json, sys, tarfile
with tarfile.open(sys.argv[1]) as archive:
    (entry,) = json.load(archive.extractfile("manifest.json"))
    print("sha256:" + entry["Config"].rsplit("/", 1)[-1].removesuffix(".json"))
' "$temp/image.tar")
minikube -p "$profile" image load "$temp/image.tar"
k() { minikube -p "$profile" kubectl -- --request-timeout=65s "$@"; }
k get node -o custom-columns='ARCH:.status.nodeInfo.architecture,RUNTIME:.status.nodeInfo.containerRuntimeVersion'
runtime_id=$(minikube -p "$profile" ssh -- "sudo crictl inspecti docker.io/library/$image" |
    python3 -c 'import json, sys; print(json.load(sys.stdin)["status"]["id"])')
printf 'archive config=%s node config=%s\n' "$config" "$runtime_id"
test "$runtime_id" = "$config"
sed "s/docker-learn-placeholder/$image/g" minikube.yaml | k apply -f -
k rollout status deployment/reader --timeout=60s
k -n kube-system rollout status deployment/coredns --timeout=60s
sed "s/docker-learn-placeholder/$image/g" minikube-job.yaml | k apply -f -
if ! k wait --for=condition=complete job/verify-batch --timeout=55s; then
    k get pods -o wide || true
    k logs job/verify-batch || true
    k get events --field-selector involvedObject.kind=Pod || true
    exit 1
fi
output=$(k logs job/verify-batch)
printf '%s\n' "$output"
grep -Fxq 'HTTP 200' <<<"$output"
grep -Fxq complete <<<"$output"
k get pod -o custom-columns='POD:.metadata.name,IMAGE:.spec.containers[0].image,IMAGE_ID:.status.containerStatuses[0].imageID'
k get pod -o json | python3 -c '
import json, sys
pods = json.load(sys.stdin)["items"]
ids = [container["imageID"] for pod in pods
       for container in pod["status"].get("containerStatuses", [])]
if ids != [sys.argv[1]] * 2:
    sys.exit(f"Reader and verifier must run the candidate config; observed {ids}")
' "$config"
