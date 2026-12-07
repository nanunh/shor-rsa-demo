#!/usr/bin/env python3
"""Hybrid key exchange: X25519 + ML-KEM-768, the way browsers do it today.

    python rsa-lattice-2/code/learn/hybrid_kem.py

TLS calls this X25519MLKEM768. The connection's secret combines a classical
X25519 secret and a post-quantum ML-KEM secret, so an attacker must break
BOTH to read the traffic. Message layout follows RFC 10024 (August 2026,
formerly draft-ietf-tls-ecdhe-mlkem), sections 4.1 to 4.3. The final step uses HKDF-SHA256 as a simple
stand-in for the full TLS 1.3 key schedule.

TEACHING CODE ONLY. Not constant-time. Do not use it to protect anything.
"""

import hashlib
import hmac
import os

from kyber_py.ml_kem import ML_KEM_768

from lattice_toy import public_key, x25519


def banner(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def hkdf_sha256(secret: bytes, info: bytes, length: int = 32) -> bytes:
    prk = hmac.new(b"\x00" * 32, secret, hashlib.sha256).digest()
    return hmac.new(prk, info + b"\x01", hashlib.sha256).digest()[:length]


def main():
    banner("1. The browser (client) sends two public keys in one message")
    x_priv_c = os.urandom(32)
    x_pub_c = public_key(x_priv_c)
    ek, dk = ML_KEM_768.keygen()
    client_share = ek + x_pub_c
    print(f"  ML-KEM-768 public key: {len(ek):,} bytes")
    print(f"  X25519 public key:     {len(x_pub_c)} bytes")
    print(f"  Client key share:      {len(client_share):,} bytes (ML-KEM first, then X25519)")

    banner("2. The server answers with an ML-KEM ciphertext and its own X25519 key")
    x_priv_s = os.urandom(32)
    x_pub_s = public_key(x_priv_s)
    mlkem_ss_s, ct = ML_KEM_768.encaps(ek)
    x_ss_s = x25519(x_priv_s, x_pub_c)
    server_share = ct + x_pub_s
    print(f"  Server key share: {len(server_share):,} bytes "
          f"({len(ct):,} ciphertext + {len(x_pub_s)} X25519)")

    banner("3. Both sides compute the same combined secret")
    mlkem_ss_c = ML_KEM_768.decaps(dk, ct)
    x_ss_c = x25519(x_priv_c, x_pub_s)
    combined_c = mlkem_ss_c + x_ss_c
    combined_s = mlkem_ss_s + x_ss_s
    print(f"  ML-KEM secret: {mlkem_ss_c.hex()}")
    print(f"  X25519 secret: {x_ss_c.hex()}")
    print(f"  Combined ({len(combined_c)} bytes) -> {'MATCH' if combined_c == combined_s else 'DIFFERENT'}")
    key_c = hkdf_sha256(combined_c, b"demo session key")
    key_s = hkdf_sha256(combined_s, b"demo session key")
    print(f"  Session key:   {key_c.hex()}  -> {'MATCH' if key_c == key_s else 'DIFFERENT'}")

    banner("4. Why hybrid")
    print("  If a future quantum computer breaks X25519, the ML-KEM half still protects")
    print("  the session. If someone finds a flaw in the newer ML-KEM, the X25519 half")
    print("  still protects it. The cost is 2,272 extra bytes of handshake data (about 2.2 KB).")


if __name__ == "__main__":
    main()
