#!/usr/bin/env bash
set -euo pipefail

t() {
    local label=$1
    shift

    kubectl exec "$@" -- true >/dev/null

    if kubectl exec "$@" -- wget -qO- -T 3 \
        http://api.shop.svc.cluster.local:8080 \
        >/dev/null 2>&1
    then
        printf "%-28s ALLOWED\n" "$label"
    else
        printf "%-28s BLOCKED\n" "$label"
    fi
}

t "shop/web     -> api" -n shop deploy/web
t "shop/rogue   -> api" -n shop rogue
t "outsider/probe -> api" -n outsider probe
