import random
import unittest

from shor_rsa import (
    ClassicalOracle, SimulatedQuantum, break_rsa, brute_force_order,
    decrypt, encrypt, generate_keys,
)

QUIET = lambda *a, **k: None  # noqa: E731


class TestToyRSA(unittest.TestCase):
    def test_textbook_numbers(self):
        pub, priv = generate_keys(61, 53, 17)
        self.assertEqual((pub.n, priv.phi, priv.d), (3233, 3120, 2753))
        self.assertEqual(encrypt(65, pub), 2790)
        self.assertEqual(decrypt(2790, 3233, 2753), 65)

    def test_period_numbers_from_notes(self):
        self.assertEqual(brute_force_order(3, 3233), 260)
        self.assertEqual(pow(3, 130, 3233), 794)
        self.assertEqual(brute_force_order(2, 3233), 780)
        self.assertEqual(pow(2, 390, 3233), 3232)  # the "-1" failure case

    def test_rejects_bad_e(self):
        with self.assertRaises(ValueError):
            generate_keys(61, 53, 3)  # 3 divides phi = 3120


class TestAttack(unittest.TestCase):
    def _run(self, finder, p=61, q=53, m=65, a=3, seed=1):
        pub, priv = generate_keys(p, q, 17)
        c = encrypt(m, pub)
        res = break_rsa(pub.n, pub.e, c, finder, random.Random(seed), log=QUIET, first_a=a or None)
        self.assertEqual(sorted((res["p"], res["q"])), sorted((p, q)))
        self.assertEqual(res["d"], priv.d)
        self.assertEqual(res["m"], m)

    def test_oracle(self):
        self._run(ClassicalOracle(log=QUIET))

    def test_oracle_bad_a_retries(self):
        self._run(ClassicalOracle(log=QUIET), a=2)

    def test_simulated_quantum_many_seeds(self):
        for seed in range(5):
            self._run(SimulatedQuantum(rng=random.Random(seed), log=QUIET), seed=seed)

    def test_simulated_quantum_small_n(self):
        self._run(SimulatedQuantum(rng=random.Random(0), log=QUIET), p=7, q=11, m=9, a=0)


if __name__ == "__main__":
    unittest.main()
