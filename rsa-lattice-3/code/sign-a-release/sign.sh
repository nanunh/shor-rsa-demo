#!/usr/bin/env bash
# Sign a file (a release, a download, a document) with a post-quantum private key.
#
#     ./sign.sh  maker.key  myapp-2.1.tar.gz          # writes myapp-2.1.tar.gz.sig
#
# Works with any key OpenSSL can sign with; make one with
#     openssl genpkey -algorithm ML-DSA-65 -out maker.key           # everyday signatures
#     openssl genpkey -algorithm SLH-DSA-SHA2-128s -out maker.key   # long-lived (firmware, roots)

set -euo pipefail
[ $# -eq 2 ] || { echo "usage: $0 PRIVATE.key FILE" >&2; exit 2; }
openssl pkeyutl -sign -rawin -inkey "$1" -in "$2" -out "$2.sig"
echo "Signed $2 -> $2.sig ($(wc -c < "$2.sig" | tr -d ' ') bytes)"
