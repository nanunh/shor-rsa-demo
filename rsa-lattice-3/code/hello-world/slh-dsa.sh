#!/usr/bin/env bash
# SLH-DSA hello world with OpenSSL: sign and verify, and see the size and speed cost.
#
#     ./slh-dsa.sh
#
# The same idea as rsa-lattice-2/code/learn/slhdsa_demo.py, now with OpenSSL.
# SLH-DSA relies only on hash functions, not on lattices.

source "$(dirname "$0")/../lib.sh"
require openssl
make_workdir

ms() { date +%s%N | cut -c1-13; }   # milliseconds since 1970

banner "1. A device maker makes a long-lived SLH-DSA signing key"
openssl genpkey -algorithm SLH-DSA-SHA2-128s -out maker.key
openssl pkey -in maker.key -pubout -out maker.pub
openssl pkey -in maker.key -pubout -outform DER -out maker.pub.der
say "openssl genpkey -algorithm SLH-DSA-SHA2-128s -out maker.key"
say ""
say "Public key: $(size maker.pub.der) bytes (the 32-byte key from FIPS 205, plus 18 bytes of"
say "standard wrapping). It is small enough to build into every device at the factory."

banner "2. The maker signs a firmware update"
printf 'Thermostat firmware v2.1: fixes heating schedule bug' > firmware.bin
t0=$(ms); openssl pkeyutl -sign -rawin -inkey maker.key -in firmware.bin -out firmware.sig; t1=$(ms)
say "openssl pkeyutl -sign -rawin -inkey maker.key -in firmware.bin -out firmware.sig"
say ""
say "Signature: $(short firmware.sig), made in $((t1 - t0)) ms."
say "Compare 3,309 bytes for ML-DSA-65 and 64 bytes for Ed25519."

banner "3. A device checks the update before installing it"
if openssl pkeyutl -verify -rawin -pubin -inkey maker.pub -in firmware.bin -sigfile firmware.sig >/dev/null 2>&1; then
    say "Genuine update:  VALID   -> install"
else
    say "Genuine update:  INVALID (this should never happen)"; exit 1
fi
sed 's/v2.1/v6.6/' firmware.bin > tampered.bin
if openssl pkeyutl -verify -rawin -pubin -inkey maker.pub -in tampered.bin -sigfile firmware.sig >/dev/null 2>&1; then
    say "Tampered update: VALID (this should never happen)"; exit 1
else
    say "Tampered update: INVALID -> reject"
fi

banner "4. The trade-off: the 'f' (fast) variant"
openssl genpkey -algorithm SLH-DSA-SHA2-128f -out fast.key
t0=$(ms); openssl pkeyutl -sign -rawin -inkey fast.key -in firmware.bin -out fast.sig; t1=$(ms)
say "SLH-DSA-SHA2-128f signature: $(size fast.sig) bytes, made in $((t1 - t0)) ms"
say "SLH-DSA-SHA2-128s signature: $(size firmware.sig) bytes"
say "'s' gives smaller signatures and signs slowly; 'f' signs faster but its"
say "signatures are over twice as large. Both suit signatures made rarely and"
say "trusted for years, such as firmware and root certificates."
