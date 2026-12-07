#!/usr/bin/env python3
"""How much bigger are the post-quantum keys? A size table, measured where possible.

    python rsa-lattice-2/code/learn/sizes.py

ML-KEM, ML-DSA and SLH-DSA sizes are measured by running the Python implementations
(and match FIPS 203, FIPS 204 and FIPS 205). RSA, X25519 and Ed25519 sizes are the raw
sizes fixed by their standards (RFC 8017, RFC 7748, RFC 8032); real encodings
such as certificates add a few dozen bytes of wrapping.
"""

from kyber_py.ml_kem import ML_KEM_512, ML_KEM_768, ML_KEM_1024
from dilithium_py.ml_dsa import ML_DSA_44, ML_DSA_65, ML_DSA_87
from slhdsa import KeyPair, sha2_128f, sha2_128s


def row(name, pub, out, label, note=""):
    print(f"  {name:<14}{pub:>8,} B   {out:>8,} B  {label:<11}{note}")


def main():
    lattice = []  # (name, measured size, RSA-2048 size, elliptic-curve size) for the ratio summary
    print("\nKey exchange: public key, and what the other side sends back\n")
    print(f"  {'Algorithm':<14}{'Public key':>10}   {'Sent back':>10}")
    row("RSA-2048", 256, 256, "ciphertext", "  breakable by a large quantum computer")
    row("RSA-3072", 384, 384, "ciphertext", "  breakable by a large quantum computer")
    row("X25519", 32, 32, "public key", "  breakable by a large quantum computer")
    for name, kem in (("ML-KEM-512", ML_KEM_512), ("ML-KEM-768", ML_KEM_768), ("ML-KEM-1024", ML_KEM_1024)):
        ek, _ = kem.keygen()
        _, ct = kem.encaps(ek)
        lattice += [(name + " public key", len(ek), 256, 32), (name + " ciphertext", len(ct), 256, 32)]
        row(name, len(ek), len(ct), "ciphertext", "  <- used in browsers today (X25519MLKEM768)" if name == "ML-KEM-768" else "")

    print("\nSignatures: public key and signature\n")
    print(f"  {'Algorithm':<14}{'Public key':>10}   {'Signature':>10}")
    row("RSA-2048", 256, 256, "", "")
    row("Ed25519", 32, 64, "", "")
    for name, dsa in (("ML-DSA-44", ML_DSA_44), ("ML-DSA-65", ML_DSA_65), ("ML-DSA-87", ML_DSA_87)):
        pk, sk = dsa.keygen()
        sig = dsa.sign(sk, b"x")
        lattice += [(name + " public key", len(pk), 256, 32), (name + " signature", len(sig), 256, 64)]
        row(name, len(pk), len(sig), "", "  <- used in these demos" if name == "ML-DSA-65" else "")
    for name, params in (("SLH-DSA-128f", sha2_128f), ("SLH-DSA-128s", sha2_128s)):
        kp = KeyPair.gen(params)
        row(name, len(kp.pub.digest()), len(kp.sign_pure(b"x", randomize=True)), "", "  <- hash-based backup")
    vs_rsa = [size / rsa for _, size, rsa, _ in lattice]
    vs_ec = [size / ec for _, size, _, ec in lattice]
    print("\n  The takeaway: lattice (ML-KEM and ML-DSA) keys, ciphertexts and signatures are")
    print(f"  {min(vs_rsa):.0f} to {max(vs_rsa):.0f} times larger than RSA-2048's, and "
          f"{min(vs_ec):.0f} to {max(vs_ec):.0f} times larger than X25519's and Ed25519's.")
    print("  That is why the playbook says to test networks, hardware security modules")
    print("  and certificate chains before switching.\n")


if __name__ == "__main__":
    main()
