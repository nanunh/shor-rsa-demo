#!/usr/bin/env bash
# ML-DSA hello world with OpenSSL: Alice signs "Pay Bob $100"; a forged "$900" is rejected.
#
#     ./ml-dsa.sh
#
# The same story as rsa-lattice-2/code/learn/mldsa_demo.py, now with OpenSSL.

source "$(dirname "$0")/../lib.sh"
require openssl
make_workdir

banner "1. Alice makes an ML-DSA-65 signing key"
openssl genpkey -algorithm ML-DSA-65 -out alice.key
openssl pkey -in alice.key -pubout -out alice.pub
openssl pkey -in alice.key -pubout -outform DER -out alice.pub.der
say "openssl genpkey -algorithm ML-DSA-65 -out alice.key"
say "openssl pkey -in alice.key -pubout -out alice.pub"
say ""
say "Her public (verification) key: $(size alice.pub.der) bytes"
say "(the 1,952-byte key from FIPS 204, plus 22 bytes of standard wrapping)."

banner "2. Alice signs a payment instruction"
printf 'Pay Bob $100' > payment.txt
openssl pkeyutl -sign -rawin -inkey alice.key -in payment.txt -out payment.sig
say "openssl pkeyutl -sign -rawin -inkey alice.key -in payment.txt -out payment.sig"
say ""
say "Message:   $(cat payment.txt)"
say "Signature: $(short payment.sig)"
say "An RSA-2048 signature is 256 bytes; an Ed25519 signature is 64 bytes."

banner "3. Bob checks the signature"
say "openssl pkeyutl -verify -rawin -pubin -inkey alice.pub -in payment.txt -sigfile payment.sig"
if openssl pkeyutl -verify -rawin -pubin -inkey alice.pub -in payment.txt -sigfile payment.sig >/dev/null 2>&1; then
    say "Original message '$(cat payment.txt)':  VALID"
else
    say "Original message: INVALID (this should never happen)"; exit 1
fi
printf 'Pay Bob $900' > forged.txt
if openssl pkeyutl -verify -rawin -pubin -inkey alice.pub -in forged.txt -sigfile payment.sig >/dev/null 2>&1; then
    say "Forged message '$(cat forged.txt)':    VALID (this should never happen)"; exit 1
else
    say "Forged message '$(cat forged.txt)':    INVALID -> rejected"
fi
