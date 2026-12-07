#!/usr/bin/env bash
# Check whether the tools installed on this machine can run the post-quantum examples.
#
#     ./check-tools.sh                  # check everything and explain each result
#     ./check-tools.sh openssl ssh      # check only these (used by the examples)
#     ./check-tools.sh --quiet openssl  # print nothing unless something is missing
#
# Components: openssl, ssh, sshd, nginx, curl.
# Exits 0 if every requested component is ready, 1 otherwise.

set -uo pipefail

QUIET=0
if [ "${1:-}" = "--quiet" ]; then QUIET=1; shift; fi
WANT=("$@")
[ ${#WANT[@]} -eq 0 ] && WANT=(openssl ssh sshd nginx curl)

FAILED=0
ok()   { [ $QUIET -eq 1 ] || printf '  [ ok ]  %s\n' "$*"; }
bad()  { printf '  [MISSING]  %s\n' "$*" >&2; FAILED=1; }

# True if version $1 is at least $2 (both like 3.5.5).
at_least() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n1)" = "$2" ]; }

find_sshd() {
    command -v sshd 2>/dev/null && return
    for p in /usr/sbin/sshd /usr/local/sbin/sshd; do [ -x "$p" ] && { echo "$p"; return; }; done
    return 1
}

check_openssl() {
    if ! command -v openssl >/dev/null; then bad "openssl is not installed"; return; fi
    local v; v="$(openssl version | awk '{print $2}')"
    if ! at_least "$v" 3.5.0; then
        bad "openssl $v is too old: ML-KEM, ML-DSA and SLH-DSA need OpenSSL 3.5 or later"
        return
    fi
    local alg
    for alg in ML-KEM-768; do
        openssl list -kem-algorithms 2>/dev/null | grep -q "$alg" || { bad "openssl $v does not list $alg"; return; }
    done
    for alg in ML-DSA-65 SLH-DSA-SHA2-128s; do
        openssl list -signature-algorithms 2>/dev/null | grep -q "$alg" || { bad "openssl $v does not list $alg"; return; }
    done
    openssl list -tls-groups 2>/dev/null | tr ':' '\n' | grep -qx 'X25519MLKEM768' \
        || { bad "openssl $v does not list the X25519MLKEM768 TLS group"; return; }
    ok "openssl $v: has ML-KEM-768, ML-DSA-65, SLH-DSA-SHA2-128s and the X25519MLKEM768 TLS group"
}

check_ssh() {
    if ! command -v ssh >/dev/null; then bad "ssh (the OpenSSH client) is not installed"; return; fi
    local v; v="$(ssh -V 2>&1 | sed -E 's/^OpenSSH_([0-9.]+[p0-9]*).*/\1/')"
    if ssh -Q kex | grep -qx 'mlkem768x25519-sha256'; then
        ok "ssh $v: offers the hybrid key exchange mlkem768x25519-sha256"
    else
        bad "ssh $v does not offer mlkem768x25519-sha256 (needs OpenSSH 9.9 or later; 10.0 or later uses it by default)"
    fi
}

check_sshd() {
    local s; if ! s="$(find_sshd)"; then bad "sshd (the OpenSSH server) is not installed"; return; fi
    # sshd comes from the same OpenSSH package as ssh, so the client's list tells us what it supports.
    if ssh -Q kex 2>/dev/null | grep -qx 'mlkem768x25519-sha256'; then
        ok "sshd ($s): installed, from an OpenSSH that supports mlkem768x25519-sha256"
    else
        bad "sshd ($s): this OpenSSH does not support mlkem768x25519-sha256"
    fi
}

check_nginx() {
    local n; n="$(command -v nginx 2>/dev/null || { [ -x /usr/sbin/nginx ] && echo /usr/sbin/nginx; })" || true
    if [ -z "$n" ]; then bad "nginx is not installed"; return; fi
    local built; built="$("$n" -V 2>&1 | sed -nE 's/.*built with OpenSSL ([0-9.]+).*/\1/p')"
    if [ -n "$built" ] && at_least "$built" 3.5.0; then
        ok "nginx: built with OpenSSL $built, so it can offer X25519MLKEM768"
    else
        bad "nginx is built with OpenSSL ${built:-unknown}; X25519MLKEM768 needs OpenSSL 3.5 or later"
    fi
}

check_curl() {
    if command -v curl >/dev/null; then ok "curl: present (used to fetch a page over post-quantum HTTPS)"
    else bad "curl is not installed"; fi
}

[ $QUIET -eq 1 ] || { echo; echo "Checking this machine's tools for post-quantum support"; echo; }
for c in "${WANT[@]}"; do
    case "$c" in
        openssl|ssh|sshd|nginx|curl) "check_$c" ;;
        *) echo "unknown component: $c (choose from openssl ssh sshd nginx curl)" >&2; exit 2 ;;
    esac
done

if [ $FAILED -ne 0 ]; then
    cat >&2 <<'EOF'

  Some tools are too old or missing. These examples need OpenSSL 3.5+ and
  OpenSSH 10+, from your distribution's own packages. Known to work:
  Ubuntu 26.04 LTS, Ubuntu 25.10 and Debian 13. Ubuntu 24.04 and 22.04 ship
  OpenSSL 3.0 and are too old. See the README for the install command.
EOF
    exit 1
fi
[ $QUIET -eq 1 ] || { echo; echo "  All checked tools are ready."; }
exit 0
