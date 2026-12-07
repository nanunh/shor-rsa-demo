#!/usr/bin/env bash
# Check a file's post-quantum signature before trusting it.
#
#     ./verify.sh  maker.pub  myapp-2.1.tar.gz          # reads myapp-2.1.tar.gz.sig
#     ./verify.sh  maker.pub  myapp-2.1.tar.gz  other.sig
#
# Exit status: 0 if the signature is valid for this exact file and this public key, 1 if not.

set -uo pipefail
[ $# -ge 2 ] || { echo "usage: $0 PUBLIC.pub FILE [SIGNATURE]" >&2; exit 2; }
PUB="$1"; FILE="$2"; SIG="${3:-$2.sig}"
if openssl pkeyutl -verify -rawin -pubin -inkey "$PUB" -in "$FILE" -sigfile "$SIG" >/dev/null 2>&1; then
    echo "VALID: $FILE was signed by the holder of $PUB and has not changed"
    exit 0
else
    echo "INVALID: do not install $FILE (changed after signing, or not signed by $PUB)"
    exit 1
fi
