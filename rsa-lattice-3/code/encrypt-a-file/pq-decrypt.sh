#!/usr/bin/env bash
# Decrypt a file made by pq-encrypt.sh, using the recipient's ML-KEM private key.
#
#     ./pq-decrypt.sh RECIPIENT.key  INPUT.pqf  OUTPUT
#
# Checks the HMAC tag first, and writes OUTPUT only if the file is intact.
# Exits 1, writing nothing, if the file was tampered with or the key is wrong.

set -euo pipefail
[ $# -eq 3 ] || { echo "usage: $0 RECIPIENT.key INPUT.pqf OUTPUT" >&2; exit 2; }
KEY="$1"; IN="$2"; OUT="$3"
INFO="rsa-lattice-3 pq-file v1"
CT_LEN=1088; IV_LEN=16; TAG_LEN=32

hex() { od -An -v -tx1 "$1" | tr -d ' \n'; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT

# Split the file into its parts.
[ "$(head -c 4 "$IN")" = "PQF1" ] || { echo "not a pq-encrypt.sh file" >&2; exit 1; }
# (dd reads each fixed-size part directly; piping tail into head would fail on large files.)
part() { dd if="$IN" of="$T/$1" bs=1 skip="$2" count="$3" status=none; }
part kem.ct 4                       $CT_LEN
part iv     $((4 + CT_LEN))          $IV_LEN
part tag    $((4 + CT_LEN + IV_LEN)) $TAG_LEN
tail -c +$((5 + CT_LEN + IV_LEN + TAG_LEN)) "$IN" > "$T/body"
[ "$(wc -c < "$T/tag")" -eq $TAG_LEN ] || { echo "file is too short to be a pq-encrypt.sh file" >&2; exit 1; }

# 1. Recover the shared secret with the private key.
openssl pkeyutl -decap -inkey "$KEY" -in "$T/kem.ct" -secret "$T/kem.ss"

# 2. The same two keys the sender derived.
openssl kdf -keylen 64 -kdfopt digest:SHA256 -kdfopt hexkey:"$(hex "$T/kem.ss")" \
    -kdfopt info:"$INFO" -binary -out "$T/keys" HKDF
ENC_KEY="$(head -c 32 "$T/keys" | od -An -v -tx1 | tr -d ' \n')"
MAC_KEY="$(tail -c 32 "$T/keys" | od -An -v -tx1 | tr -d ' \n')"

# 3. Check the tag before decrypting anything.
printf 'PQF1' > "$T/magic"
cat "$T/magic" "$T/kem.ct" "$T/iv" "$T/body" > "$T/authed"
openssl mac -digest SHA256 -macopt hexkey:"$MAC_KEY" -in "$T/authed" -binary -out "$T/tag.check" HMAC
if ! cmp -s "$T/tag" "$T/tag.check"; then
    echo "REJECTED: the file was changed after encryption, or this is the wrong private key" >&2
    exit 1
fi
openssl enc -d -aes-256-ctr -K "$ENC_KEY" -iv "$(hex "$T/iv")" -in "$T/body" -out "$OUT"
