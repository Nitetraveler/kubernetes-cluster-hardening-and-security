# Engineering Decisions

Author: Tariq Hussain

- Host-side image imports resolved kind image pull failures.
- Explicit amd64 imports resolved multi-platform archive errors.
- Trivy results cover OS packages.
- Package upgrades removed recorded HIGH and CRITICAL findings.
- Both image repositories were independently signature verified.
- Local Cosign transparency-log verification was disabled.
- Original validator digest selection has a repository-selection limitation.
- Kyverno tag matching and rejection output handling were corrected.
- Existing namespaces were labelled before Gatekeeper enforcement.
- Falco upgraded from 0.38.1 to 0.45.2 for kernel compatibility.
- All three runtime detection tests passed.
- Sensitive-file alert lacked Kubernetes metadata enrichment.
- Audit retention follows lab requirements: 7 days, 3 backups, 50 MB.
- Three audit threshold discrepancies remain documented.
- Final CIS results: 44 PASS, 5 FAIL, 11 WARN.
- Full CIS compliance is not claimed.
- Original validator preserved unchanged: 30 PASS, 0 FAIL.
