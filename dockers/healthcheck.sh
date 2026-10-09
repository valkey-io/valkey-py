#!/bin/sh

port=${1:?Port argument required}
attempts=0
while [ "$attempts" -lt 20 ]; do
    [ "$(valkey-cli --raw -p "$port" ping)" = PONG ] && exit 0
    attempts=$((attempts + 1))
    sleep 0.5
done
exit 1
