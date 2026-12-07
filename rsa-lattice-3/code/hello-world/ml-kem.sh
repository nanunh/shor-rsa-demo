#!/usr/bin/env bash
# ML-KEM hello world with OpenSSL: Alice and Bob agree on a secret key.
#
#     ./ml-kem.sh
#
# The same story as rsa-lattice-2/code/learn/mlkem_demo.py, now with the
# OpenSSL command-line tool instead of teaching code.

source "$(dirname "$0")/../lib.sh"
require openssl
make_workdir

banner "1. Alice makes an ML-KEM-768 key pair"
openssl genpkey -algorithm ML-KEM-768 -out alice.key
openssl pkey -in alice.key -pubout -out alice.pub
openssl pkey -in alice.key -pubout -outform DER -out alice.pub.der
say "openssl genpkey -algorithm ML-KEM-768 -out alice.key"
say "openssl pkey -in alice.key -pubout -out alice.pub"
say ""
say "Her public key, which she can give to anyone: $(size alice.pub.der) bytes."
say "That is the 1,184-byte key from FIPS 203, plus 22 bytes of standard wrapping"
say "that says which algorithm it is. Her private key stays in alice.key."

banner "2. Bob uses Alice's public key to create a shared secret"
openssl pkeyutl -encap -inkey alice.pub -pubin -out ciphertext.bin -secret bob-secret.bin
say "openssl pkeyutl -encap -inkey alice.pub -pubin -out ciphertext.bin -secret bob-secret.bin"
say ""
say "Bob's copy of the secret:  $(short bob-secret.bin)"
say "What he sends to Alice:    $(short ciphertext.bin)"
say "He does not choose the secret. ML-KEM makes it for him, along with a"
say "ciphertext that only Alice's private key can open."

banner "3. Alice opens the ciphertext with her private key"
openssl pkeyutl -decap -inkey alice.key -in ciphertext.bin -secret alice-secret.bin
say "openssl pkeyutl -decap -inkey alice.key -in ciphertext.bin -secret alice-secret.bin"
say ""
say "Alice's copy of the secret: $(short alice-secret.bin)"
if cmp -s alice-secret.bin bob-secret.bin; then
    say "-> MATCH. Both now hold the same 32-byte key, ready for a cipher such as AES."
else
    say "-> DIFFERENT (this should never happen)"; exit 1
fi

banner "4. What Eve recorded"
say "Eve saw the public key ($(size alice.pub.der) bytes) and the ciphertext ($(size ciphertext.bin) bytes)."
say "Without Alice's private key she cannot recover the secret, and there is no"
say "number to factor, so Shor's algorithm has nothing to attack."
