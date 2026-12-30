#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
profile="dk-reader-$$-$RANDOM"
image=${LAB_IMAGE:-"$profile:lab"}
expected=${EXPECTED_IMAGE_ID:-}
[[ "$image" =~ ^[a-z0-9-]+:[a-z0-9-]+$ ]] || { echo 'use a local lab tag' >&2; exit 2; }
docker info --format 'daemon={{.OSType}}/{{.Architecture}}'
temp=$(mktemp -d)
export KUBECONFIG="$temp/kubeconfig"
touch "$KUBECONFIG"
cleanup() {
    minikube -p "$profile" delete
    if [[ -z ${LAB_IMAGE:-} ]]; then docker image rm "$image" >/dev/null 2>&1 || true; fi
    rm -f "$temp/kubeconfig" "$temp/image.tar"
    rmdir "$temp"
}
trap cleanup EXIT
if [[ -z ${LAB_IMAGE:-} ]]; then docker build --build-arg IMAGE_REPORT_SLOT=2026-01-01T08:10:00Z -t "$image" .; fi
engine_id=$(docker image inspect "$image" --format '{{.Id}}')
test -z "$expected" || test "$engine_id" = "$expected"
docker image inspect "$image" --format 'candidate={{.Id}} architecture={{.Architecture}}'
minikube -p "$profile" start --driver=docker --container-runtime=containerd \
    --listen-address=127.0.0.1 --disable-driver-mounts --auto-update-drivers=false \
    --cpus=2 --memory=2200 --wait-timeout=120s
archive=${LAB_ARCHIVE:-"$temp/image.tar"}
if [[ -z ${LAB_ARCHIVE:-} ]]; then docker save -o "$archive" "$image"; fi
config=$(python3 -c '
import hashlib, json, sys, tarfile
with tarfile.open(sys.argv[1]) as archive:
    (entry,) = json.load(archive.extractfile("manifest.json"))
    print("sha256:" + hashlib.sha256(archive.extractfile(entry["Config"]).read()).hexdigest())
' "$archive")
minikube -p "$profile" image load "$archive"
k() { minikube -p "$profile" kubectl -- --request-timeout=65s "$@"; }
k get node -o custom-columns='ARCH:.status.nodeInfo.architecture,RUNTIME:.status.nodeInfo.containerRuntimeVersion'
runtime_id=$(minikube -p "$profile" ssh -- "sudo crictl inspecti docker.io/library/$image" |
    python3 -c 'import json, sys; print(json.load(sys.stdin)["status"]["id"])')
printf 'engine image ID=%s\n' "$engine_id"
printf 'archive config=%s node config=%s\n' "$config" "$runtime_id"
test "$runtime_id" = "$config"
sed "s/docker-learn-placeholder/$image/g" minikube.yaml | k apply -f -
k rollout status deployment/reader --timeout=60s
k -n kube-system rollout status deployment/coredns --timeout=60s
job() {
    sed "s/docker-learn-placeholder/$image/g" minikube-job.yaml | k apply -f -
}
# Change only reader configuration; its socket and image do not change.
k set env deployment/reader REPORT=duplicate
k rollout status deployment/reader --timeout=60s
job
k wait --for=condition=failed job/verify-batch --timeout=55s
bad=$(k logs job/verify-batch)
printf '%s\n' "$bad"
grep -Fxq 'HTTP 200' <<<"$bad"
grep -Fq '"delivery_verdict": "corrupt_bytes"' <<<"$bad"
k delete job verify-batch --timeout=30s
k rollout undo deployment/reader
k rollout status deployment/reader --timeout=60s
restored=$(k exec deployment/reader -- printenv REPORT)
printf 'restored REPORT=%s\n' "$restored"
test "$restored" = good
job
if ! k wait --for=condition=complete job/verify-batch --timeout=55s; then
    k get pods -o wide || true
    k logs job/verify-batch || true
    k get events --field-selector involvedObject.kind=Pod || true
    exit 1
fi
output=$(k logs job/verify-batch)
printf '%s\n' "$output"
receipt=$(grep '^{' <<<"$output")
grep -Fq '"delivery_verdict": "delivered"' <<<"$receipt"

# containerd may report config ID directly or an image reference in Pod status.
refs=$(k get pod -o json | python3 -c '
import json, sys
ids = [c["imageID"] for p in json.load(sys.stdin)["items"]
       if not p["metadata"].get("deletionTimestamp")
       for c in p["status"].get("containerStatuses", [])]
if len(ids) != 2 or not all(ids):
    sys.exit(f"Expected reader and verifier imageIDs, observed {ids}")
print(*ids, sep="\n")
')
while IFS= read -r ref; do
    printf 'pod imageID=%s\n' "$ref"
    if [[ "${ref#containerd://}" != "$config" ]]; then
        runtime_ref=${ref#*://}
        [[ "$runtime_ref" =~ ^[a-zA-Z0-9_./:@-]+$ ]]
        observed=$(minikube -p "$profile" ssh -- "sudo crictl inspecti $runtime_ref" |
            python3 -c 'import json, sys; print(json.load(sys.stdin)["status"]["id"])')
        test "$observed" = "$config"
    fi
done <<<"$refs"
if [[ -n ${EVIDENCE_DIR:-} ]]; then
    printf '%s\n' "$receipt" > "$EVIDENCE_DIR/kube-delivery.json"
    k get deployment/reader -o yaml > "$EVIDENCE_DIR/kube-reader.yaml"
    k get pod -o json > "$EVIDENCE_DIR/kube-pods.json"
    k get node -o custom-columns='ARCH:.status.nodeInfo.architecture,RUNTIME:.status.nodeInfo.containerRuntimeVersion' > "$EVIDENCE_DIR/kube-node.txt"
fi
