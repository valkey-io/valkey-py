#!/bin/sh

if [ -n "${VALKEY_PASSWORD:-}" ]; then
    export VALKEYCLI_AUTH="$VALKEY_PASSWORD"
fi

cluster_ready() {
    port=${START_PORT:-16379}
    while [ "$port" -le "${END_PORT:-16384}" ]; do
        info=$(valkey-cli --raw -p "$port" CLUSTER INFO) || return 1
        info=$(printf '%s\n' "$info" | tr -d '\r')
        printf '%s\n' "$info" | grep -qx 'cluster_state:ok' || return 1
        printf '%s\n' "$info" | grep -qx 'cluster_slots_assigned:16384' || return 1
        printf '%s\n' "$info" | grep -qx 'cluster_slots_ok:16384' || return 1
        port=$((port + 1))
    done
}

attempts=0
while [ "$attempts" -lt 60 ]; do
    cluster_ready && exit 0
    attempts=$((attempts + 1))
    sleep 0.5
done
exit 1
