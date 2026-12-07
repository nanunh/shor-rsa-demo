# rsa-lattice-2: the replacement (Post 2)

**The question it answers:** what replaces RSA, and why does Shor's algorithm have nothing to attack in it?

This folder is the second part of the series. It covers **the replacement**: how lattice encryption hides its secret in noise, the real standards ML-KEM, ML-DSA and SLH-DSA, the hybrid key exchange browsers use, and what the switch costs in size. It does not cover breaking RSA ([`rsa-lattice-1/`](../rsa-lattice-1/)) or switching the new standards on with real tools ([`rsa-lattice-3/`](../rsa-lattice-3/)).

## What's here

| File | What it is |
|---|---|
| [`technical-brief.md`](technical-brief.md) | Technical Brief 2, *Why lattices survive Shor*: RSA's hidden pattern, learning with errors, the honest caveat, the cost of the switch, and the new algorithms at a glance. |
| [`code/`](code/README.md) | The guide and its Python teaching demos: learning with errors worked by hand, ML-KEM, ML-DSA, SLH-DSA, the hybrid exchange and a size comparison. With 10 tests. Teaching code only, not for protecting anything. |

## What's in this folder, in order

**Technical Brief 2** explains why the replacement is safe from the attack in Post 1. It starts by recalling RSA's weakness: a hidden repeating pattern whose length gives away the key, which is exactly what a quantum computer is good at finding. It then explains the replacement's idea, learning with errors: the secret is hidden in a set of equations that each carry a small random error. Without the errors the equations are easy to solve; with them, no fast method is known on ordinary or quantum computers, and there is no repeating pattern to find. The brief is honest that this is strong evidence rather than proof, which is why the first deployments are hybrid. It also sets out what the switch costs, mainly larger keys and signatures, and describes each new algorithm: ML-KEM for agreeing on keys, ML-DSA for everyday signatures, SLH-DSA as the conservative backup, and the two still on the way (FN-DSA and HQC).

**The code** in [`code/`](code/README.md) is a guide with Python demos that you can read line by line. It builds up in this order.

- [`learn/lwe_by_hand.py`](code/learn/lwe_by_hand.py) encrypts one letter with a toy learning-with-errors scheme ([`learn/lattice_toy/lwe.py`](code/learn/lattice_toy/lwe.py)), with numbers small enough to check on paper. It shows that decryption works because the errors are small, and that without the errors ordinary equation solving recovers the secret.
- [`learn/mlkem_demo.py`](code/learn/mlkem_demo.py) brings back Alice, Bob and Eve from Post 1, now with the real ML-KEM-768 standard. Alice and Bob agree on the same secret, and Eve's attack from Post 1 has nothing to work on.
- [`learn/mldsa_demo.py`](code/learn/mldsa_demo.py) signs "Pay Bob $100" with ML-DSA-65 and shows the same signature failing on "Pay Bob $900".
- [`learn/slhdsa_demo.py`](code/learn/slhdsa_demo.py) signs a firmware update with SLH-DSA, which relies only on hash functions, and shows its cost in signature size and signing time.
- [`learn/hybrid_kem.py`](code/learn/hybrid_kem.py) combines classical X25519 ([`learn/lattice_toy/x25519.py`](code/learn/lattice_toy/x25519.py)) with ML-KEM, the way browsers do today, so that an attacker must break both.
- [`learn/sizes.py`](code/learn/sizes.py) measures how much larger the new keys and signatures are than RSA and elliptic-curve ones.

[`code/tests/`](code/tests/test_learn.py) holds 10 tests that check every demo. [`code/requirements.txt`](code/requirements.txt) lists the pure-Python libraries used (kyber-py, dilithium-py and slh-dsa). All of this is teaching code: it is slow and not hardened, and must not be used to protect anything.

## Start here

1. Read [Technical Brief 2](technical-brief.md), sections 1 to 3.
2. Run the demos (set-up is in the [root README](../README.md#set-up-once)):

   ```bash
   python rsa-lattice-2/code/learn/lwe_by_hand.py   # learning with errors, by hand
   python rsa-lattice-2/code/learn/mlkem_demo.py    # the real ML-KEM standard
   ```

3. Read [`code/README.md`](code/README.md) for every demo and what it shows.

**Previous:** [`rsa-lattice-1/`](../rsa-lattice-1/), the threat. **Next:** [`rsa-lattice-3/`](../rsa-lattice-3/), switching it on.
