#!/usr/bin/env bash
# Run every rsa-lattice-3 example and check that each shows what it should.
#
#     rsa-lattice-3/code/tests/run-all.sh            # local only: no internet needed
#     rsa-lattice-3/code/tests/run-all.sh --online   # also check public websites and servers
#
# Exits 0 only if every check passes.

set -uo pipefail
CODE="$(cd "$(dirname "$0")/.." && pwd)"
ONLINE=0; [ "${1:-}" = "--online" ] && ONLINE=1
OFFLINE_FLAG=--offline; [ $ONLINE -eq 1 ] && OFFLINE_FLAG=""
PASS=0; FAIL=0

# check NAME COMMAND EXPECTED-TEXT...: run COMMAND; it must exit 0 and print every EXPECTED-TEXT.
check() {
    local name="$1" cmd="$2"; shift 2
    local out rc missing=""
    out="$(bash -c "$cmd" 2>&1)"; rc=$?
    for want in "$@"; do grep -qF -- "$want" <<<"$out" || missing="$missing [$want]"; done
    if [ $rc -eq 0 ] && [ -z "$missing" ]; then
        printf '  PASS  %s\n' "$name"; PASS=$((PASS + 1))
    else
        printf '  FAIL  %s (exit %s; missing:%s)\n' "$name" "$rc" "${missing:- none}"; FAIL=$((FAIL + 1))
        sed 's/^/        | /' <<<"$out" | tail -n 8
    fi
}

echo "Running the rsa-lattice-3 examples"
check "tools are new enough"   "$CODE/check-tools.sh" "All checked tools are ready"
if [ $FAIL -ne 0 ]; then
    echo; echo "  Stopping: this machine's tools are too old or missing (see above)."; exit 1
fi
check "hello world: ML-KEM"    "$CODE/hello-world/ml-kem.sh"  "-> MATCH" "(1088 bytes)" "1206 bytes"
check "hello world: ML-DSA"    "$CODE/hello-world/ml-dsa.sh"  "VALID" "INVALID -> rejected" "(3309 bytes)"
check "hello world: SLH-DSA"   "$CODE/hello-world/slh-dsa.sh" "VALID   -> install" "INVALID -> reject" "(7856 bytes)" "17088 bytes"
check "encrypt a file"         "$CODE/encrypt-a-file/run.sh"  "-> MATCH" "Eve uses her own private key:   REJECTED" "in transit: REJECTED"
check "HTTPS"                  "$CODE/https/run.sh $OFFLINE_FLAG" \
      "(offers X25519MLKEM768):  X25519MLKEM768" "REFUSED (no group in common)" \
      "Hello over post-quantum HTTPS" "/ X25519MLKEM768 /" "X25519   <- still served"
check "SSH"                    "$CODE/ssh/run.sh $OFFLINE_FLAG" \
      "kex: algorithm: mlkem768x25519-sha256" "logged in as" "refused: no matching key exchange method found"
check "sign a release"         "$CODE/sign-a-release/run.sh" \
      "VALID: thermo-app-2.1.tar.gz was signed" "(3309 bytes)" "A. Malware" "B. The attacker"
# Both attacks in sign-a-release must be rejected (the script exits 1 if either is accepted).

if [ $ONLINE -eq 1 ]; then
    check "check-site.sh: a post-quantum site" "$CODE/https/check-site.sh www.cloudflare.com" "post-quantum      (X25519MLKEM768)"
    check "check-server.sh: a post-quantum SSH server" "$CODE/ssh/check-server.sh github.com" "post-quantum"
fi

echo
echo "  $PASS passed, $FAIL failed"
[ $FAIL -eq 0 ]
