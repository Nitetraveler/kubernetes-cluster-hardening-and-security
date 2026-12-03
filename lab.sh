#!/usr/bin/env bash

export LAB_HOME="$HOME/k8s-sec-lab"

case ":$PATH:" in
    *":$LAB_HOME/bin:"*) ;;
    *) export PATH="$LAB_HOME/bin:$PATH" ;;
esac

export KUBECONFIG="$LAB_HOME/kubeconfig"
export KIND_CLUSTER_NAME=secure
export CP=secure-control-plane

export NO_PROXY="localhost,127.0.0.1,0.0.0.0,::1,10.96.0.0/12,192.168.0.0/16,172.16.0.0/12,.svc,.cluster.local,kind-registry"
export no_proxy="$NO_PROXY"

etcdctl_k() {
    kubectl -n kube-system exec etcd-secure-control-plane -- etcdctl \
        --endpoints=https://127.0.0.1:2379 \
        --cacert=/etc/kubernetes/pki/etcd/ca.crt \
        --cert=/etc/kubernetes/pki/etcd/server.crt \
        --key=/etc/kubernetes/pki/etcd/server.key "$@"
}
