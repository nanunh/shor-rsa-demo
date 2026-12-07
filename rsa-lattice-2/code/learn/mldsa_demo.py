#!/usr/bin/env python3
"""Digital signatures with ML-DSA-65 (FIPS 204), the lattice replacement for RSA signatures.

    python rsa-lattice-2/code/learn/mldsa_demo.py

Uses dilithium-py, a pure-Python implementation written for reading, not for
production: it is slow and not hardened against timing attacks.
"""

from dilithium_py.ml_dsa import ML_DSA_65


def banner(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def short(b: bytes) -> str:
    return f"{b[:8].hex()}...  ({len(b):,} bytes)"


def main():
    banner("1. Alice makes an ML-DSA-65 signing key")
    pk, sk = ML_DSA_65.keygen()
    print(f"  Public (verification) key: {short(pk)}")
    print(f"  Private (signing) key:     {short(sk)}")

    banner("2. Alice signs a payment instruction")
    msg = b"Pay Bob $100"
    sig = ML_DSA_65.sign(sk, msg)
    print(f"  Message:   {msg.decode()}")
    print(f"  Signature: {short(sig)}")
    print("  An RSA-2048 signature is 256 bytes; an Ed25519 signature is 64 bytes.")

    banner("3. Bob checks the signature")
    print(f"  Original message:      {'VALID' if ML_DSA_65.verify(pk, msg, sig) else 'INVALID'}")
    forged = b"Pay Bob $900"
    print(f"  '{forged.decode()}': {'VALID' if ML_DSA_65.verify(pk, forged, sig) else 'INVALID'}")

    banner("4. Why signatures are less urgent than key exchange")
    print("  A recorded conversation can be decrypted years later, so key exchange")
    print("  must move first. A signature only has to resist forgery while it is")
    print("  being checked, so signatures can follow. The exception is anything")
    print("  checked for many years, such as root certificates and device firmware,")
    print("  which needs a long lead time.")


if __name__ == "__main__":
    main()
