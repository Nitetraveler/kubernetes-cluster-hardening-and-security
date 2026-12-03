#!/usr/bin/env bash
cd ~/k8s-sec-lab
pass=0; fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; pass=$((pass+1)); else echo "FAIL  $1"; fail=$((fail+1)); fi; }
ek() { kubectl -n kube-system exec etcd-secure-control-plane -- etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt --key=/etc/kubernetes/pki/etcd/server.key "$@"; }

# Setup
check "Setup: Calico running on all nodes" "[ \$(kubectl -n kube-system get ds calico-node -o jsonpath='{.status.numberReady}') -eq 2 ]"
check "Setup: registry reachable" "curl -sf http://localhost:5001/v2/_catalog | grep -q shop/web"
# Task 1
check "T1: scheduler --profiling=false" "kubectl -n kube-system get pod kube-scheduler-secure-control-plane -o yaml | grep -q -- '--profiling=false'"
check "T1: controller-manager --profiling=false" "kubectl -n kube-system get pod kube-controller-manager-secure-control-plane -o yaml | grep -q -- '--profiling=false'"
check "T1: kube-bench 1.3.2 and 1.4.1 PASS" "[ \$(grep -cE '^\[PASS\] 1\.(3\.2|4\.1) ' bench-after.txt) -eq 2 ]"
# Task 2
check "T2: apiserver has encryption config" "kubectl -n kube-system get pod kube-apiserver-secure-control-plane -o yaml | grep -q encryption-provider-config"
check "T2: db-creds encrypted in etcd" "ek get /registry/secrets/shop/db-creds | grep -aq 'k8s:enc:aescbc:v1:key1'"
check "T2: no plaintext password in etcd" "! ek get /registry/secrets/shop/db-creds | grep -aq 'S3cr3t-P@ss'"
# Task 3
check "T3: alice can list pods in shop" "[ \$(kubectl --context alice auth can-i list pods -n shop) = yes ]"
check "T3: alice cannot get secrets" "[ \$(kubectl --context alice auth can-i get secrets -n shop) = no ]"
check "T3: alice cannot exec" "[ \$(kubectl --context alice auth can-i create pods --subresource=exec -n shop) = no ]"
check "T3: alice cannot read kube-system" "[ \$(kubectl --context alice auth can-i list pods -n kube-system) = no ]"
check "T3: shop-app SA automount disabled" "[ \$(kubectl -n shop get sa shop-app -o jsonpath='{.automountServiceAccountToken}') = false ]"
# Task 4
check "T4: web image signed" "COSIGN_PASSWORD= cosign verify --key cosign.pub --insecure-ignore-tlog=true \$(docker inspect --format '{{index .RepoDigests 0}}' localhost:5001/shop/web:1.0)"
check "T4: api image signed" "COSIGN_PASSWORD= cosign verify --key cosign.pub --insecure-ignore-tlog=true \$(docker inspect --format '{{index .RepoDigests 0}}' localhost:5001/shop/api:1.0)"
check "T4: kubesec score of bad pod negative" "[ \$(kubesec scan manifests/bad-pod.yaml | jq '.[0].score') -lt 0 ]"
# Task 5
check "T5: shop enforces restricted" "[ \$(kubectl get ns shop -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}') = restricted ]"
check "T5: bad pod rejected" "! kubectl apply --dry-run=server -f manifests/bad-pod.yaml"
check "T5: web and api available" "kubectl -n shop wait --for=condition=Available deploy/web deploy/api --timeout=10s"
check "T5: web runs non-root" "[ \$(kubectl -n shop exec deploy/web -- id -u) -ne 0 ]"
check "T5: web root fs read-only" "! kubectl -n shop exec deploy/web -- touch /etc/x"
# Task 6
check "T6: web -> api allowed" "kubectl -n shop exec deploy/web -- wget -qO- -T 3 http://api:8080"
check "T6: rogue -> api blocked" "! kubectl -n shop exec rogue -- wget -qO- -T 3 http://api.shop.svc.cluster.local:8080"
check "T6: outsider -> api blocked" "! kubectl -n outsider exec probe -- wget -qO- -T 3 http://api.shop.svc.cluster.local:8080"
# Task 7
check "T7: Kyverno blocks foreign registry" "./kyv-test.sh nginxinc/nginx-unprivileged:1.27-alpine | grep -q restrict-image-registries"
check "T7: Kyverno blocks :latest" "./kyv-test.sh localhost:5001/shop/web:latest | grep -q disallow-latest-tag"
check "T7: Kyverno allows approved image" "./kyv-test.sh localhost:5001/shop/web:1.0 | grep -q 'server dry run'"
check "T7: Gatekeeper blocks unlabelled namespace" "! kubectl create namespace gk-probe --dry-run=server"
# Task 8
check "T8: Falco running on both nodes" "[ \$(kubectl -n falco get ds falco -o jsonpath='{.status.numberReady}') -eq 2 ]"
kubectl -n shop exec deploy/web -- wget -qO- -T 3 http://api:8080 >/dev/null 2>&1; sleep 5
check "T8: custom Falco rule fired" "kubectl -n falco logs -l app.kubernetes.io/name=falco -c falco --since=10m | grep -q 'Network tool run in shop'"

echo "----------------------------------------"
echo "Result: $pass passed, $fail failed"
