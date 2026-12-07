# Hello world: the three new standards with OpenSSL

Three short scripts, one per standard. Each makes a key with OpenSSL, uses it once, and prints every command it runs, so you can type the same commands yourself. They repeat the Post 2 teaching demos ([`mlkem_demo.py`](../../../rsa-lattice-2/code/learn/mlkem_demo.py), [`mldsa_demo.py`](../../../rsa-lattice-2/code/learn/mldsa_demo.py), [`slhdsa_demo.py`](../../../rsa-lattice-2/code/learn/slhdsa_demo.py)) with the production tool instead of teaching code.

## `ml-kem.sh`: agreeing on a key (FIPS 203)

Alice makes a key pair, Bob uses her public key to create a shared secret, and Alice recovers the same secret with her private key.

```bash
openssl genpkey -algorithm ML-KEM-768 -out alice.key          # Alice: key pair
openssl pkey -in alice.key -pubout -out alice.pub             # Alice: the public half, to share
openssl pkeyutl -encap -inkey alice.pub -pubin \
        -out ciphertext.bin -secret bob-secret.bin            # Bob: secret + ciphertext for Alice
openssl pkeyutl -decap -inkey alice.key \
        -in ciphertext.bin -secret alice-secret.bin           # Alice: the same secret
```

```text
  Her public key, which she can give to anyone: 1206 bytes.
  Bob's copy of the secret:  e195e83af5f342ab...  (32 bytes)
  What he sends to Alice:    6c753f26f992f179...  (1088 bytes)
  Alice's copy of the secret: e195e83af5f342ab...  (32 bytes)
  -> MATCH. Both now hold the same 32-byte key, ready for a cipher such as AES.
```

The public key is 1,206 bytes: the 1,184-byte key that FIPS 203 defines, plus 22 bytes of standard wrapping (the "SubjectPublicKeyInfo" header that says which algorithm the key is for). The secret values change on every run.

## `ml-dsa.sh`: everyday signatures (FIPS 204)

Alice signs "Pay Bob $100"; the signature checks out, and the same signature on "Pay Bob $900" is rejected.

```bash
openssl genpkey -algorithm ML-DSA-65 -out alice.key
openssl pkeyutl -sign -rawin -inkey alice.key -in payment.txt -out payment.sig
openssl pkeyutl -verify -rawin -pubin -inkey alice.pub -in payment.txt -sigfile payment.sig
```

```text
  Signature: 3148d01bc988b4e0...  (3309 bytes)
  Original message 'Pay Bob $100':  VALID
  Forged message 'Pay Bob $900':    INVALID -> rejected
```

`-rawin` tells OpenSSL to sign the message itself; ML-DSA does its own hashing internally.

## `slh-dsa.sh`: the hash-based backup (FIPS 205)

A device maker signs a thermostat firmware update with SLH-DSA, which relies only on hash functions, not on lattices. The genuine update is accepted, a tampered one is rejected, and the script times both variants.

```text
  Public key: 50 bytes (the 32-byte key from FIPS 205, plus 18 bytes of standard wrapping)
  Signature: 80252e2847d2a0c4...  (7856 bytes), made in 318 ms.
  Genuine update:  VALID   -> install
  Tampered update: INVALID -> reject
  SLH-DSA-SHA2-128f signature: 17088 bytes, made in 22 ms
  SLH-DSA-SHA2-128s signature: 7856 bytes
```

The "s" variant gives smaller signatures and signs slowly; the "f" variant signs about fifteen times faster but its signatures are more than twice as large. Timings depend on your machine.

**Tested on** Ubuntu 26.04 LTS (OpenSSL 3.5.5) and Debian 13 (OpenSSL 3.5.10), 7 December 2026.
