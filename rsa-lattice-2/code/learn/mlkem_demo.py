#!/usr/bin/env python3
"""Alice, Bob and Eve again, this time with ML-KEM-768 (FIPS 203).

    python rsa-lattice-2/code/learn/mlkem_demo.py

Uses kyber-py, a pure-Python implementation written for reading, not for
production: it is slow and not hardened against timing attacks.
"""

from kyber_py.ml_kem import ML_KEM_768


def banner(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def short(b: bytes) -> str:
    return f"{b[:8].hex()}...  ({len(b):,} bytes)"


def main():
    banner("1. Alice makes an ML-KEM-768 key pair")
    ek, dk = ML_KEM_768.keygen()
    print(f"  Public (encapsulation) key:  {short(ek)}")
    print(f"  Private (decapsulation) key: {short(dk)}")
    print("  For comparison, an RSA-2048 public key is about 256 bytes of modulus.")

    banner("2. Bob uses Alice's public key to create a shared secret")
    key_bob, ct = ML_KEM_768.encaps(ek)
    print(f"  Bob's copy of the shared key: {key_bob.hex()}")
    print(f"  What he sends Alice:          {short(ct)}")
    print("  With RSA, Bob would encrypt a key he chose. With ML-KEM the key is")
    print("  created by the exchange itself: Bob gets it, Alice recovers it.")

    banner("3. Alice recovers the same shared key")
    key_alice = ML_KEM_768.decaps(dk, ct)
    print(f"  Alice's copy of the shared key: {key_alice.hex()}")
    print(f"  -> {'MATCH' if key_alice == key_bob else 'DIFFERENT'}. Both now use it with an ordinary")
    print("     cipher such as AES to encrypt the actual conversation.")

    banner("4. What Eve has")
    print(f"  Eve recorded the public key ({len(ek):,} bytes) and the ciphertext ({len(ct):,} bytes).")
    print("  Against RSA, she would factor n with Shor's algorithm. Here there is no n")
    print("  to factor: the key hides a secret inside 768 noisy equations mod 3329,")
    print("  the same idea as rsa-lattice-2/code/learn/lwe_by_hand.py with much bigger numbers.")
    print("  This is why recorded traffic protected by ML-KEM stays safe if a large")
    print("  quantum computer is built later ('harvest now, decrypt later' fails).")


if __name__ == "__main__":
    main()
