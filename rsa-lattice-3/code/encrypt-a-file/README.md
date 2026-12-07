# Encrypt a file for a colleague with ML-KEM

Bob encrypts a confidential report so that only Alice's ML-KEM private key can open it. Files kept for years (contracts, health records, board papers) are exactly the data that "harvest now, decrypt later" threatens, which is why [Step 2 of the Playbook](../../../PLAYBOOK.md#step-2-prioritise-by-how-long-the-data-must-stay-secret) puts long-lived data first.

```bash
rsa-lattice-3/code/encrypt-a-file/run.sh
```

## Why this is a recipe, not a finished tool

As of December 2026, no tool packaged by the major Linux distributions encrypts a file to an ML-KEM key in one command: OpenSSL 3.5's `cms` command does not yet accept ML-KEM recipients, and the packaged `age` (1.2.1) has no post-quantum mode. So [`pq-encrypt.sh`](pq-encrypt.sh) and [`pq-decrypt.sh`](pq-decrypt.sh) build it from standard OpenSSL commands, to show exactly how ML-KEM protects a file:

1. **ML-KEM-768 encapsulation** to Alice's public key gives a fresh 32-byte secret, and a 1,088-byte ciphertext that only her private key can open. Every file gets a new secret.
2. **HKDF-SHA256** turns that secret into two independent 32-byte keys: one to encrypt, one to authenticate.
3. **AES-256-CTR** encrypts the file, and **HMAC-SHA256** covers everything (encrypt-then-MAC), so any change is detected *before* anything is decrypted.

The output file is: `PQF1` (4 bytes) | ML-KEM ciphertext (1,088) | IV (16) | HMAC tag (32) | encrypted file.

This is a sound, standard construction, but use it to learn the method. For daily use, prefer a maintained tool once your distribution ships one that supports ML-KEM.

## The story

```bash
openssl genpkey -algorithm ML-KEM-768 -out alice.key       # Alice
openssl pkey -in alice.key -pubout -out alice.pub          # Alice sends this to Bob
./pq-encrypt.sh alice.pub report.txt report.pqf            # Bob
./pq-decrypt.sh alice.key report.pqf decrypted.txt         # Alice
```

```text
  report.pqf:  1215 bytes = 4 (header) + 1,088 (ML-KEM ciphertext)
               + 16 (IV) + 32 (HMAC tag) + 75 (encrypted report)
  Decrypted: Q3 board report: revenue $4.2M, acquisition talks with Acme Corp continue.
  -> MATCH: identical to Bob's original
  Eve uses her own private key:   REJECTED: the file was changed after encryption, or this is the wrong private key
  Eve changes one byte in transit: REJECTED: the file was changed after encryption, or this is the wrong private key
```

Beyond the story, the tools were tested with files from 0 bytes to 50 MB, and with 213 single-byte changes at every part of the file (header, ciphertext, IV, tag and body); every change was rejected and nothing was written.

**Tested on** Ubuntu 26.04 LTS (OpenSSL 3.5.5) and Debian 13 (OpenSSL 3.5.10), 7 December 2026.
