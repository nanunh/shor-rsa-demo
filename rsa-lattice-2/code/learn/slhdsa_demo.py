#!/usr/bin/env python3
"""Signatures with SLH-DSA (FIPS 205): the conservative, hash-based backup to ML-DSA.

    python rsa-lattice-2/code/learn/slhdsa_demo.py

SLH-DSA's security rests only on hash functions (here SHA-256), not on
lattices. If a flaw were ever found in lattice cryptography, SLH-DSA would be
unaffected. The price is large signatures and slow signing, so it suits
signatures that are made rarely and must be trusted for many years, such as
device firmware and root certificates.

Uses slh-dsa, a Python implementation of FIPS 205 written for study, not
hardened for production use.
"""

import time

from slhdsa import KeyPair, sha2_128f, sha2_128s


def banner(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def short(b: bytes) -> str:
    return f"{b[:8].hex()}...  ({len(b):,} bytes)"


def main():
    banner("1. A device maker creates a long-lived firmware signing key")
    t0 = time.perf_counter()
    kp = KeyPair.gen(sha2_128s)
    t1 = time.perf_counter()
    pub = kp.pub.digest()
    print(f"  Parameter set: SLH-DSA-SHA2-128s ('s' = small signatures, slow signing)")
    print(f"  Public key: {short(pub)}  <- built into every device at the factory")
    print(f"  Key generation took {t1 - t0:.2f} s.")
    print("  The public key is tiny. Devices may trust it for 10 to 20 years.")

    banner("2. The maker signs a firmware update")
    firmware = b"Thermostat firmware v2.1: fixes heating schedule bug"
    t0 = time.perf_counter()
    sig = kp.sign_pure(firmware, randomize=True)
    t1 = time.perf_counter()
    print(f"  Firmware:  {firmware.decode()}")
    print(f"  Signature: {short(sig)}")
    print(f"  Signing took {t1 - t0:.2f} s in Python (compiled libraries are much faster).")
    print("  For comparison, an ML-DSA-65 signature is 3,309 bytes, Ed25519 is 64.")

    banner("3. A device checks the update before installing it")
    ok = kp.verify_pure(firmware, sig)
    tampered = firmware.replace(b"v2.1", b"v6.6")
    bad = kp.verify_pure(tampered, sig)
    print(f"  Genuine update:  {'VALID   -> install' if ok else 'INVALID -> reject'}")
    print(f"  Tampered update: {'VALID   -> install' if bad else 'INVALID -> reject'}")

    banner("4. The trade-off: the 'f' (fast) variant")
    kp_f = KeyPair.gen(sha2_128f)
    t0 = time.perf_counter()
    sig_f = kp_f.sign_pure(firmware, randomize=True)
    t1 = time.perf_counter()
    print(f"  SLH-DSA-SHA2-128f signature: {len(sig_f):,} bytes, signed in {t1 - t0:.2f} s")
    print(f"  SLH-DSA-SHA2-128s signature: {len(sig):,} bytes")
    print("  'f' signs faster but its signatures are over twice as large. Both are")
    print("  far larger than ML-DSA, which is why ML-DSA is the everyday choice and")
    print("  SLH-DSA is kept for rare, long-lived signatures.")

    banner("5. Why keep a hash-based backup at all")
    print("  ML-KEM and ML-DSA both rest on lattice problems. SLH-DSA rests only on")
    print("  the hash function being secure, an assumption cryptographers have")
    print("  decades of confidence in. Using it for root keys and firmware means a")
    print("  surprise in lattice research could not undermine the devices' trust anchor.")


if __name__ == "__main__":
    main()
