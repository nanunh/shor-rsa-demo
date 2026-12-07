# shor-rsa-demo

A runnable, step-by-step demonstration of **how Shor's algorithm could be used to hack RSA**,
shown on a toy key small enough that every value can be checked by hand.
It does not break real RSA keys: the quantum step is simulated on an ordinary
computer, and real 2048-bit keys remain far beyond any quantum computer today.

Three characters:

- **Alice** generates an RSA key pair and publishes the public key.
- **Bob** encrypts a message with it.
- **Eve** sees only the public key and the ciphertext. She factors n with
  Shor's algorithm, rebuilds Alice's private key and reads the message.

The point it makes: **finding the cycle length is the only step that needs a
quantum computer.** Everything else is fast classical math.

**New: [Technical Brief](TECHNICAL-BRIEF.md)** on the state of RSA in December 2026: the
rumours versus the facts, what quantum computers can and can't do today, the
RSA-896 break, and a prioritised action plan for IT teams.
The short version for leadership is the [Executive Brief on LinkedIn](https://www.linkedin.com/pulse/executive-brief-what-rsa-rumours-mean-your-nanu-swamy-ypwrc/).

**New: [Migration guide](migration/README.md)** for moving from RSA to lattice cryptography: runnable demos of how lattice encryption works, the new ML-KEM and ML-DSA standards side by side with RSA, and a seven-step [Migration Playbook](migration/PLAYBOOK.md).

> Toy code for teaching. No padding, tiny primes. Do not use it to protect anything.

## Run it

Requires Python 3.8+. `numpy` is only needed for the simulated quantum step.
Everything installs into a local virtual environment (`.venv/` inside this
folder), not into your global Python. Delete the folder to remove it.

**Linux / macOS**

```bash
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python demo.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python demo.py
```

If PowerShell refuses to run the activate script, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use
`.venv\Scripts\activate.bat` from cmd instead.

Run `deactivate` when you're done. Next time, just activate again; no
reinstall needed.

No numpy at all? `python demo.py --mode oracle` runs with plain Python.

Options (with the environment activated):

```bash
python demo.py                      # 61 x 53, simulated quantum measurement (default)
python demo.py --mode oracle        # quantum step as a black box; no numpy needed
python demo.py --a 2                # watch a bad choice of a get rejected and retried
python demo.py --p 7 --q 11 --m 9   # your own primes and message
python demo.py --seed 42            # different random measurements
python -m unittest -v               # run the tests
```

## What it prints (default run, abridged)

```
PART 1  ALICE generates her keys
  modulus            n = p x q = 61 x 53 = 3233
  totient            phi = (p-1)(q-1) = 60 x 52 = 3120
  public exponent    e = 17   (gcd(e, phi) = 1)
  private exponent   d = e^-1 mod phi = 2753

PART 2  BOB encrypts a message with Alice's public key
  message            m = 65  (ASCII code for 'A')
  ciphertext         c = m^e mod n = 65^17 mod 3233 = 2790

PART 3  EVE attacks, knowing ONLY n, e and c
  Step 1 (classical): gcd(3, 3233) = 1
  Step 2 (QUANTUM):   find the cycle length r of 3^x mod 3233
    [quantum run 1] Q = 2^24 = 16,777,216, measured y = 15,873,827
        y/Q = 0.94615382  ->  continued fractions: 123/130  ->  candidate r = 130
        check: 3^130 mod 3233 = 794 != 1 (only a divisor of r); run again and combine (lcm)
    [quantum run 2] Q = 2^24 = 16,777,216, measured y = 10,905,190
        y/Q = 0.64999998  ->  continued fractions: 13/20  ->  candidate r = 20
        check: 3^260 mod 3233 = 1  -> cycle length r = 260
  Step 3 (classical): a^(r/2) = 3^130 mod 3233 = 794
  Step 4 (classical): gcd(793, 3233) = 61,  gcd(795, 3233) = 53
  Step 5 (classical): phi = 3120,  d = 17^-1 mod 3120 = 2753
  Step 6 (classical): m = 2790^2753 mod 3233 = 65

PART 4  CHECK
  Eve's d = 2753   Alice's d = 2753   -> MATCH
  Eve's m = 65     Bob's m   = 65     -> MATCH
```

## How the attack works

Factoring n reduces to **finding a cycle length** (mathematicians call it *order finding*). Pick a number a and look at
a^1, a^2, a^3, ... mod n. The sequence eventually returns to 1 and repeats.
The number of steps is the cycle length r.

If r is even, then a^r - 1 = (a^(r/2) - 1)(a^(r/2) + 1) is a multiple of n.
Usually neither factor is a multiple of n on its own, so p sits in one
and q in the other, and a gcd pulls each out.

| # | Step | Who | Toy (n = 3233) |
|---|------|-----|----------------|
| 1 | pick a; check gcd(a, n) = 1 | classical | a = 3 |
| 2 | **find the cycle length r of a^x mod n** | **quantum** | r = 260 |
| 3 | need r even and a^(r/2) != -1 (mod n), else new a | classical | 3^130 mod 3233 = 794 |
| 4 | p = gcd(a^(r/2) - 1, n), q = gcd(a^(r/2) + 1, n) | classical | 61, 53 |
| 5 | phi = (p-1)(q-1), d = e^-1 mod phi | classical | 3120, 2753 |
| 6 | m = c^d mod n | classical | 65 |

Step 2 has no known fast classical method; the cycle length can be nearly as large
as n. A quantum computer finds it in time polynomial in the number of digits.

## The quantum step: two stand-ins

There is no quantum computer here, so `shor_rsa/period.py` offers two
stand-ins with the same interface:

- **`--mode oracle`**: brute-force counting returns r directly. Simple, but
  it hides how the quantum computer actually reports its answer.
- **`--mode simulate`** (default): reproduces what a real quantum computer
  would **output**. After the Quantum Fourier Transform, measuring the input
  register gives a single number y near k * Q / r for a random k. The
  probability of each y is computed exactly:

  ```
  P(y) = sin^2(pi*M*r*y/Q) / (sin^2(pi*r*y/Q) * Q*M)
  ```

  Eve's code then recovers r from y alone with continued fractions, and runs
  again when the measurement misleads her (for example, k shares a factor
  with r and she only gets a divisor of r).

**Honest caveat:** a classical computer can't produce these measurement
statistics without knowing r, so the simulated *device* computes r
internally. Eve's *post-processing* never sees it; she gets only (y, Q),
which is exactly what a real device would return.

## Toy vs real

| | This demo | Real RSA-2048 |
|---|---|---|
| n | 3233 (12 bits) | 2048 bits (~617 digits) |
| Quantum register | 24 qubits (Q = 2^24 >= n^2) | ~4096 logical qubits in the textbook circuit; ~1,450 in optimised 2026 designs (Sharma & Lau) |
| Hardware needed | none (simulated) | Estimates range from 22,593 physical qubits (Alice & Bob, 2026, cat qubits) to under a million (Gidney, 2025, [arXiv:2505.15917](https://arxiv.org/abs/2505.15917)), running for days, on hardware that does not exist yet. See the [Technical Brief](TECHNICAL-BRIEF.md#5-can-a-quantum-computer-do-it-today). |
| Exists today? | yes | no |

## Layout

```
demo.py                  the story: Alice, Bob, Eve, check
shor_rsa/rsa_toy.py      key generation, encrypt, decrypt (textbook RSA)
shor_rsa/period.py       cycle-length finding: classical oracle and simulated quantum
shor_rsa/attack.py       Shor's classical wrapper + rebuilding the private key
tests/                   unittest suite
TECHNICAL-BRIEF.md       the state of RSA (Dec 2026): rumours, facts, action plan
images/                  figures used by the Technical Brief
```
