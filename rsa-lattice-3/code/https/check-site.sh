#!/usr/bin/env bash
# Check whether a website uses post-quantum key exchange (X25519MLKEM768).
#
#     ./check-site.sh www.google.com
#     ./check-site.sh example.com 8443
#     ./check-site.sh host1 host2 host3        # several at once (port 443)
#
# Offers the hybrid post-quantum group first and classical groups after it,
# exactly as a current browser does, and reports which one the server picks.
# Exit status: 0 if every site chose post-quantum, 1 if any did not, 2 on errors.

set -uo pipefail
[ $# -ge 1 ] || { echo "usage: $0 HOST [PORT] | HOST HOST ..." >&2; exit 2; }

if [ $# -eq 2 ] && [[ "$2" =~ ^[0-9]+$ ]]; then TARGETS=("$1:$2"); else
    TARGETS=(); for h in "$@"; do TARGETS+=("$h:443"); done; fi

status=0
for t in "${TARGETS[@]}"; do
    host="${t%:*}"; port="${t##*:}"
    out="$(echo | timeout 15 openssl s_client -connect "$host:$port" -servername "$host" \
           -groups X25519MLKEM768:X25519:P-256 2>&1)"
    group="$(sed -nE 's/^Negotiated TLS1\.3 group: (.+)$/\1/p' <<<"$out" | head -n1)"
    if [ -z "$group" ] || [ "$group" = "<NULL>" ]; then
        # Classical exchanges are reported on a "Temp Key" line instead.
        group="$(sed -nE 's/^(Peer|Server) Temp Key: ([^,]+).*/\2/p' <<<"$out" | head -n1)"
    fi
    if [ -z "$group" ]; then
        printf '%-28s could not connect or no TLS 1.3 handshake\n' "$host:$port"; status=2; continue
    fi
    case "$group" in
        *MLKEM*) printf '%-28s post-quantum      (%s)\n' "$host:$port" "$group" ;;
        *)       printf '%-28s NOT post-quantum  (%s, classical only)\n' "$host:$port" "$group"
                 [ $status -eq 0 ] && status=1 ;;
    esac
done
exit $status
