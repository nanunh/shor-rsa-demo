#!/usr/bin/env bash
# Encrypt a file so that only the holder of an ML-KEM private key can read it.
#
#     ./pq-encrypt.sh RECIPIENT.pub  INPUT  OUTPUT.pqf
#
# A RECIPE THAT SHOWS THE METHOD, built only from standard OpenSSL commands:
#   1. ML-KEM-768 encapsulation to the recipient's public key gives a fresh
#      32-byte secret and a 1,088-byte ciphertext that only they can open;
#   2. HKDF-SHA256 turns that secret into an encryption key and a MAC key;
#   3. AES-256-CTR encrypts the file, and HMAC-SHA256 protects everything
#      against tampering (encrypt-then-MAC).
# Output layout: "PQF1" | ML-KEM ciphertext (1088) | IV (16) | HMAC tag (32) | encrypted file.
#
# For everyday use, prefer a finished tool once it supports ML-KEM (see README.md).

set -euo pipefail
[ $# -eq 3 ] || { echo "usage: $0 RECIPIENT.pub INPUT OUTPUT.pqf" >&2; exit 2; }
PUB="$1"; IN="$2"; OUT="$3"
INFO="rsa-lattice-3 pq-file v1"

hex() { od -An -v -tx1 "$1" | tr -d ' \n'; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT

# 1. A fresh shared secret, and the ciphertext that carries it to the recipient.
openssl pkeyutl -encap -inkey "$PUB" -pubin -out "$T/kem.ct" -secret "$T/kem.ss"

# 2. Two independent 32-byte keys from the secret.
openssl kdf -keylen 64 -kdfopt digest:SHA256 -kdfopt hexkey:"$(hex "$T/kem.ss")" \
    -kdfopt info:"$INFO" -binary -out "$T/keys" HKDF
ENC_KEY="$(head -c 32 "$T/keys" | od -An -v -tx1 | tr -d ' \n')"
MAC_KEY="$(tail -c 32 "$T/keys" | od -An -v -tx1 | tr -d ' \n')"

# 3. Encrypt, then authenticate the header, KEM ciphertext, IV and encrypted body.
openssl rand -out "$T/iv" 16
openssl enc -aes-256-ctr -K "$ENC_KEY" -iv "$(hex "$T/iv")" -in "$IN" -out "$T/body"
printf 'PQF1' > "$T/magic"
cat "$T/magic" "$T/kem.ct" "$T/iv" "$T/body" > "$T/authed"
openssl mac -digest SHA256 -macopt hexkey:"$MAC_KEY" -in "$T/authed" -binary -out "$T/tag" HMAC

cat "$T/magic" "$T/kem.ct" "$T/iv" "$T/tag" "$T/body" > "$OUT"
