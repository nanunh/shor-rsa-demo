#!/usr/bin/env bash
# Encrypt a file for a colleague with ML-KEM, using pq-encrypt.sh and pq-decrypt.sh.
#
#     ./run.sh

source "$(dirname "$0")/../lib.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"
require openssl
make_workdir

banner "1. Alice makes an ML-KEM-768 key pair and sends Bob her public key"
openssl genpkey -algorithm ML-KEM-768 -out alice.key
openssl pkey -in alice.key -pubout -out alice.pub
say "openssl genpkey -algorithm ML-KEM-768 -out alice.key"
say "openssl pkey -in alice.key -pubout -out alice.pub"

banner "2. Bob encrypts a confidential report for Alice"
printf 'Q3 board report: revenue $4.2M, acquisition talks with Acme Corp continue.\n' > report.txt
"$HERE/pq-encrypt.sh" alice.pub report.txt report.pqf
say "./pq-encrypt.sh alice.pub report.txt report.pqf"
say ""
say "report.txt:  $(size report.txt) bytes"
say "report.pqf:  $(size report.pqf) bytes = 4 (header) + 1,088 (ML-KEM ciphertext)"
say "             + 16 (IV) + 32 (HMAC tag) + $(size report.txt) (encrypted report)"
say "Each file gets a fresh ML-KEM secret, so no two files share a key."
if grep -q "Acme" report.pqf; then say "The report is readable inside report.pqf! (should never happen)"; exit 1; fi
say "Bob can now email report.pqf; nothing in it is readable without alice.key."

banner "3. Alice decrypts it with her private key"
"$HERE/pq-decrypt.sh" alice.key report.pqf decrypted.txt
say "./pq-decrypt.sh alice.key report.pqf decrypted.txt"
say ""
say "Decrypted: $(cat decrypted.txt)"
if cmp -s report.txt decrypted.txt; then say "-> MATCH: identical to Bob's original"; else say "-> DIFFERENT"; exit 1; fi

banner "4. Eve tries two attacks"
openssl genpkey -algorithm ML-KEM-768 -out eve.key
if "$HERE/pq-decrypt.sh" eve.key report.pqf eve.txt 2>eve.err; then
    say "Eve's own key opened it! (should never happen)"; exit 1
else
    say "Eve uses her own private key:   $(cat eve.err)"
fi
cp report.pqf tampered.pqf
flip_byte tampered.pqf $(( $(size tampered.pqf) - 5 ))
if "$HERE/pq-decrypt.sh" alice.key tampered.pqf tampered.txt 2>tamper.err; then
    say "A changed file was accepted! (should never happen)"; exit 1
else
    say "Eve changes one byte in transit: $(cat tamper.err)"
fi
say "Neither produced any output: pq-decrypt.sh checks the tag before decrypting."
