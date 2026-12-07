import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "learn"))

from lattice_toy import (  # noqa: E402
    BASE, Params, bits_of, decrypt_bit, encrypt_bit, from_bits, keygen, public_key,
    solve_mod, x25519,
)

H = bytes.fromhex


class TestToyLWE(unittest.TestCase):
    def test_round_trip_every_byte(self):
        rng = random.Random(1)
        p = Params()
        pk, s, _ = keygen(p, rng)
        for k in range(256):
            bits = [decrypt_bit(encrypt_bit(b, pk, rng)[0], s, p.q)[0] for b in bits_of(k)]
            self.assertEqual(from_bits(bits), k)

    def test_leftover_is_noise_plus_half_q(self):
        rng = random.Random(2)
        p = Params()
        pk, s, es = keygen(p, rng)
        ct, subset = encrypt_bit(1, pk, rng)
        _, leftover = decrypt_bit(ct, s, p.q)
        noise = sum(es[i] for i in subset)
        self.assertEqual((leftover - noise) % p.q, p.q // 2)

    def test_no_noise_means_secret_is_solvable(self):
        p = Params()
        pk, s, _ = keygen(p, random.Random(3), errors=[0] * p.m)
        self.assertEqual(solve_mod(pk.rows, p.q, p.n), s)

    def test_noise_defeats_plain_solving(self):
        p = Params()
        pk, s, _ = keygen(p, random.Random(4), errors=[1, -1, 1, 1, 0, -1, 1, 0])
        self.assertNotEqual(solve_mod(pk.rows, p.q, p.n), s)

    def test_demo_default_seed_shows_eve_failing(self):
        # lwe_by_hand.py uses seed 7; about 1 seed in 81 lets plain algebra succeed.
        p = Params()
        pk, s, _ = keygen(p, random.Random(7))
        self.assertNotEqual(solve_mod(pk.rows, p.q, p.n), s)


class TestX25519(unittest.TestCase):
    """RFC 7748 test vectors."""

    def test_one_iteration(self):  # section 5.2
        nine = BASE
        self.assertEqual(x25519(nine, nine).hex(),
                         "422c8e7a6227d7bca1350b3e2bb7279f7897b87bb6854b783c60e80311ae3079")

    def test_diffie_hellman(self):  # section 6.1
        a = H("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a")
        b = H("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")
        self.assertEqual(public_key(a).hex(),
                         "8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a")
        self.assertEqual(public_key(b).hex(),
                         "de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f")
        shared = "4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742"
        self.assertEqual(x25519(a, public_key(b)).hex(), shared)
        self.assertEqual(x25519(b, public_key(a)).hex(), shared)


class TestStandards(unittest.TestCase):
    """Round trips and sizes for the real NIST standards (FIPS 203, 204 and 205)."""

    def test_ml_kem_768(self):
        from kyber_py.ml_kem import ML_KEM_768
        ek, dk = ML_KEM_768.keygen()
        key, ct = ML_KEM_768.encaps(ek)
        self.assertEqual(ML_KEM_768.decaps(dk, ct), key)
        self.assertEqual((len(ek), len(dk), len(ct), len(key)), (1184, 2400, 1088, 32))

    def test_ml_dsa_65(self):
        from dilithium_py.ml_dsa import ML_DSA_65
        pk, sk = ML_DSA_65.keygen()
        sig = ML_DSA_65.sign(sk, b"pay Bob 100")
        self.assertTrue(ML_DSA_65.verify(pk, b"pay Bob 100", sig))
        self.assertFalse(ML_DSA_65.verify(pk, b"pay Bob 900", sig))
        self.assertEqual((len(pk), len(sk), len(sig)), (1952, 4032, 3309))

    def test_slh_dsa_sha2_128f(self):
        # 128f is used here because it signs quickly; 128s is checked in the demo.
        from slhdsa import KeyPair, sha2_128f
        kp = KeyPair.gen(sha2_128f)
        sig = kp.sign_pure(b"firmware v2.1", randomize=True)
        self.assertTrue(kp.verify_pure(b"firmware v2.1", sig))
        self.assertFalse(kp.verify_pure(b"firmware v6.6", sig))
        self.assertEqual((len(kp.pub.digest()), len(sig)), (32, 17088))


if __name__ == "__main__":
    unittest.main()
