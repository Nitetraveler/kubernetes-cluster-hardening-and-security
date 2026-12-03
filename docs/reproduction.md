# Reproduction Guide

Author: Tariq Hussain

## Implementation sequence

1. Install Docker and the required security tools.
2. Create the local registry and kind cluster.
3. Install Calico networking.
4. Run baseline CIS benchmark and remediate profiling.
5. Configure Secret encryption using a fresh encryption key.
6. Generate Alice credentials and apply RBAC.
7. Scan, rebuild and sign container images.
8. Apply restricted Pod Security and hardened deployments.
9. Configure and test NetworkPolicies.
10. Install Kyverno and Gatekeeper and test enforcement.
11. Install Falco and verify runtime detection.
12. Configure API auditing and verify audit events.
13. Run the original validator.
14. Generate portfolio graphics.

Use the supplied manifests, scripts and recorded evidence.
Generate fresh private credentials during reproduction.

This is a manual implementation guide, not an automated installer.

## Portfolio regeneration

    python3 tools/generate_portfolio.py

## Historical validation

30 passed, 0 failed.
