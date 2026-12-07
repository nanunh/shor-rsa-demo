# rsa-lattice-1: the threat (Post 1)

**The question it answers:** how does RSA work, how would a quantum computer break it, and how close is that?

This folder is the first part of the series. It covers **the problem**: RSA, Shor's algorithm, what quantum computers can do today, and why to start preparing. It does not cover lattices; those start in [`rsa-lattice-2/`](../rsa-lattice-2/).

## What's here

| File | What it is |
|---|---|
| [`technical-brief.md`](technical-brief.md) | The Technical Brief for Post 1: the rumours and the facts, how Shor's algorithm breaks RSA, the RSA-896 break, why to act now, and an action plan. A copy of the repository's front-page [`TECHNICAL-BRIEF.md`](../TECHNICAL-BRIEF.md). |
| [`code/`](code/README.md) | A Python demo that builds a textbook RSA key, uses it, then breaks it by finding the cycle length the way Shor's algorithm would (the quantum step is simulated). With 7 tests. |

The LinkedIn article for this part is the [Executive Brief](https://www.linkedin.com/pulse/executive-brief-what-rsa-rumours-mean-your-nanu-swamy-ypwrc/).

## What's in this folder, in order

**The Technical Brief** is the place to start reading. It opens with the bottom line: RSA is not broken today, but the time left to replace it is shorter than it looked. It separates the rumours from the facts, then explains why RSA works, using the textbook key n = 3233 = 61 × 53. Next it shows how Shor's algorithm would break that key: pick a number, find the cycle length of its powers, and use half of that cycle length to recover the two secret primes. After the mechanism, the brief asks how close this is in practice, covering what today's quantum computers can do, the RSA-896 break and the suspected weakness in elliptic-curve encryption. It ends with why to act now, a prioritised action plan and the replacement algorithms in brief.

**The code** in [`code/`](code/README.md) lets you watch the same attack happen, one step at a time, on numbers small enough to check by hand. It has four parts.

- [`shor_rsa/rsa_toy.py`](code/shor_rsa/rsa_toy.py) is textbook RSA: it makes a key from two small primes, encrypts a message and decrypts it. It has no padding and tiny numbers, because it is for teaching only.
- [`shor_rsa/period.py`](code/shor_rsa/period.py) is the one step that needs a quantum computer: finding the cycle length. There is no quantum computer here, so it offers two stand-ins. The first simply counts powers until they repeat, which works only because the numbers are tiny. The second reproduces what a real quantum computer would output, a single noisy measurement, from which the cycle length must be worked out, as in a real attack.
- [`shor_rsa/attack.py`](code/shor_rsa/attack.py) is the attacker, Eve. She is given only the public key and an encrypted message, and uses the cycle length to find the primes, rebuild the private key and read the message.
- [`demo.py`](code/demo.py) runs the whole story from start to finish and prints every value with an explanation. Options let you choose your own primes, or watch a bad starting number get rejected.

[`code/tests/`](code/tests/test_shor_rsa.py) holds 7 tests that check each part. [`code/requirements.txt`](code/requirements.txt) lists the one library needed (numpy, for the simulated quantum step).

## Start here

1. Read the [Technical Brief](technical-brief.md), sections 1 to 4.
2. Run the demo (set-up is in the [root README](../README.md#set-up-once)):

   ```bash
   python rsa-lattice-1/code/demo.py
   ```

3. Read [`code/README.md`](code/README.md) for what each step of the output means.

**Next:** [`rsa-lattice-2/`](../rsa-lattice-2/), the replacement.
