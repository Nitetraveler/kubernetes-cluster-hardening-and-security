# Hardening and Securing a Local Kubernetes Cluster

## ShopFast - Kubernetes Security Engineering

**Author: Tariq Hussain**

![Architecture](portfolio/architecture/01-cluster-architecture.svg)

## Executive Summary

A practical Kubernetes security project covering infrastructure,
identity, encryption, image security, network segmentation,
admission control, runtime detection and API auditing.

## Final Results

| Metric | Result |
|---|---|
| Main tasks | 8/8 |
| Original validator | 30 passed, 0 failed |
| Functional challenge | Completed |
| Portfolio graphics | 30 |
| Kubernetes nodes | 2/2 Ready |
| CIS baseline passed | 38 |
| CIS final passed | 44 |
| CIS failure reduction | 44.4% |
| Hardened image HIGH findings | 0 |
| Hardened image CRITICAL findings | 0 |
| Runtime detection tests | 3/3 |

Vulnerability findings reflect the recorded OS package scan.
Full CIS compliance is not claimed.

![Completion](portfolio/summary/30-project-completion.svg)

## Implemented Tasks

1. CIS control plane hardening.
2. AES-CBC Secret encryption at rest.
3. Least-privilege RBAC.
4. Trivy, Kubesec and Cosign image security.
5. Restricted Pod Security Admission.
6. Calico network segmentation.
7. Kyverno and Gatekeeper admission policies.
8. Falco modern eBPF runtime detection.

## Challenge

Selective Kubernetes API auditing, unauthorized access
detection, sensitive body protection and audit log rotation.

## CIS Benchmark Results

| Stage | PASS | FAIL | WARN |
|---|---:|---:|---:|
| Baseline | 38 | 9 | 13 |
| Main hardening | 40 | 7 | 13 |
| Final challenge | 44 | 5 | 11 |

![CIS Results](portfolio/analytics/12-final-cis-distribution.svg)

Three audit threshold exceptions are documented separately.

## Validation

**Result: 30 passed, 0 failed**

The original validator remains unchanged.
Both image signatures were independently verified.

[Final validation evidence](evidence/validation-final.txt)

![Validation](portfolio/analytics/16-original-validator-recovery.svg)

## Documentation

- [CIS audit exceptions](docs/cis-audit-exceptions.md)
- [Portfolio gallery](portfolio/README.md)
- [Reproduction guide](docs/reproduction.md)
- [Engineering decisions](docs/engineering-decisions.md)

## Author

**Tariq Hussain**

Kubernetes Security | DevSecOps | Cloud Security
