#!/usr/bin/env bash
set -euo pipefail

IMAGE="$1"

cat <<YAML | kubectl apply --dry-run=server -f - 2>&1
apiVersion: v1
kind: Pod
metadata: { name: kyv-test, namespace: shop }
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 101
    seccompProfile: { type: RuntimeDefault }
  containers:
  - name: t
    image: ${IMAGE}
    securityContext:
      allowPrivilegeEscalation: false
      capabilities: { drop: ["ALL"] }
YAML
