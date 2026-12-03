# CIS Audit Benchmark Exceptions

Author: Tariq Hussain

Benchmark: CIS Kubernetes 1.8
Scanner: kube-bench 0.8.0

| Control | Lab requirement | Scanner expectation |
|---|---|---|
| 1.2.18 | 7 days | 30 days |
| 1.2.19 | 3 backups | 10 backups |
| 1.2.20 | 50 MB | 100 MB |

The original lab explicitly requires the smaller values.
These values have been preserved.

The lab also contains a control-numbering discrepancy:
1.2.16 checks API server profiling, not audit logging.

API server profiling has been disabled.

Scanner results are preserved without modification.
These exceptions are lab-specific and are not a claim
of full production CIS compliance.

Functional audit verification:
- Alice Secret access denied with HTTP 403.
- Secret access recorded at Metadata level.
- Administrator exec recorded at RequestResponse level.
- Secret and ConfigMap bodies excluded from audit records.

Runtime detection limitation:
The sensitive-file Falco alert was generated successfully,
but Kubernetes metadata enrichment was unavailable for
that event.
