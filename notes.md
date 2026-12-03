# ShopFast Kubernetes Security Review

Author: Tariq Hussain

## CIS 1.1.12 - etcd data directory ownership

This control requires etcd data-directory ownership to be
restricted to the etcd account, reducing unauthorized access
to sensitive cluster state.

In this disposable kind cluster, etcd runs as a static pod
inside a containerized Kubernetes node. Changing ownership
without validating the runtime UID and permissions could
disrupt etcd availability, so this finding is documented
as a lab-specific exception rather than blindly remediated.

## Task 8 - Runtime threat detection

The restricted Pod Security Admission profile requires
non-root execution and would prevent the root-running
outsider probe from being admitted as configured.

Combined with appropriate file permissions, non-root
execution prevents unauthorized access to /etc/shadow.

Falco chart 4.6.3 (0.38.1) failed during scap_init
on Linux 7.0.0-1014-aws.

Upgrading to chart 9.2.2 (Falco 0.45.2) resolved
the startup failure while preserving modern eBPF
and the original custom detection rule.
