#!/usr/bin/env bash
# Check which key exchange an SSH server agrees with this machine's ssh client.
#
#     ./check-server.sh github.com
#     ./check-server.sh myserver.example.com 2222
#
# It only starts the connection: it reads the key exchange line, then stops
# before logging in, so it needs no account on the server.
# Exit status: 0 if post-quantum, 1 if classical, 2 if no answer.

set -uo pipefail
[ $# -ge 1 ] || { echo "usage: $0 HOST [PORT]" >&2; exit 2; }
HOST="$1"; PORT="${2:-22}"

out="$(timeout 20 ssh -v -p "$PORT" -o BatchMode=yes -o ConnectTimeout=10 \
       -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
       -o PreferredAuthentications=none "probe@$HOST" true 2>&1)"
kex="$(sed -nE 's/.*kex: algorithm: (.+)$/\1/p' <<<"$out" | head -n1)"

if [ -z "$kex" ]; then
    printf '%-28s no SSH answer (%s)\n' "$HOST:$PORT" "$(tail -n1 <<<"$out")"; exit 2
fi
case "$kex" in
    mlkem*|sntrup*) printf '%-28s post-quantum      (%s)\n' "$HOST:$PORT" "$kex"; exit 0 ;;
    *)              printf '%-28s NOT post-quantum  (%s)\n' "$HOST:$PORT" "$kex"; exit 1 ;;
esac
