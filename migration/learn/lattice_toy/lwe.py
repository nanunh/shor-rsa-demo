"""Toy "learning with errors" (LWE) encryption, small enough to check by hand.

This is Regev's 2005 scheme, the idea underneath ML-KEM, with tiny numbers.
TEACHING CODE ONLY: tiny parameters, no padding, not constant-time.
Do not use it to protect anything.

Every number lives "mod q": arithmetic wraps around at q, like a clock.

Alice's secret key is a list of n numbers, s.
Her public key is m rows. Each row is a list of n random numbers, a, plus one
number b = (a . s + e) mod q, where a . s is the dot product and e is a small
random "error" (the noise): -1, 0 or +1.

Without the noise, the public key would be a set of ordinary linear equations,
and anyone could solve them for s (see solve_mod). The noise is what turns an
easy school-algebra problem into a hard lattice problem.
"""

from dataclasses import dataclass
import random


@dataclass(frozen=True)
class Params:
    q: int = 97     # the modulus: all arithmetic wraps around at q
    n: int = 4      # how many secret numbers Alice has
    m: int = 8      # how many rows (equations) her public key has


@dataclass(frozen=True)
class PublicKey:
    params: Params
    rows: tuple     # tuple of (a, b), where a is a tuple of n numbers


@dataclass(frozen=True)
class Ciphertext:
    u: tuple        # n numbers
    v: int


def dot(a, s, q):
    return sum(x * y for x, y in zip(a, s)) % q


def centered(x, q):
    """Write x mod q as a number between -q/2 and q/2 (so 96 mod 97 shows as -1)."""
    x %= q
    return x - q if x > q // 2 else x


def keygen(params: Params, rng: random.Random, secret=None, errors=None):
    """Return (public_key, secret, errors). Pass secret/errors to fix the example."""
    q, n, m = params.q, params.n, params.m
    s = tuple(secret) if secret is not None else tuple(rng.randrange(q) for _ in range(n))
    es = tuple(errors) if errors is not None else tuple(rng.choice((-1, 0, 1)) for _ in range(m))
    rows = []
    for e in es:
        a = tuple(rng.randrange(q) for _ in range(n))
        rows.append((a, (dot(a, s, q) + e) % q))
    return PublicKey(params, tuple(rows)), s, es


def encrypt_bit(bit: int, pk: PublicKey, rng: random.Random, subset=None):
    """Bob adds up a random subset of Alice's rows, then adds q/2 if the bit is 1.

    Returns (ciphertext, subset) so the demo can show which rows were used.
    """
    q, n = pk.params.q, pk.params.n
    if subset is None:
        subset = [i for i in range(len(pk.rows)) if rng.random() < 0.5] or [0]
    u = [0] * n
    v = 0
    for i in subset:
        a, b = pk.rows[i]
        u = [(x + y) % q for x, y in zip(u, a)]
        v = (v + b) % q
    v = (v + bit * (q // 2)) % q
    return Ciphertext(tuple(u), v), tuple(subset)


def decrypt_bit(ct: Ciphertext, s, q: int):
    """Alice computes v - u . s. What is left is (sum of noise) + bit * q/2.

    The noise is small, so the result lands near 0 (bit 0) or near q/2 (bit 1).
    Returns (bit, leftover), where leftover is shown between -q/2 and q/2.
    """
    leftover = centered(ct.v - dot(ct.u, s, q), q)
    bit = 1 if abs(leftover) > q // 4 else 0
    return bit, leftover


def solve_mod(rows, q: int, n: int):
    """Solve a . s = b (mod q) for s by Gaussian elimination. q must be prime.

    This is what Eve would do if there were no noise. Uses the first rows that
    give n independent equations. Returns the tuple s, or None if none found.
    """
    mat = [list(a) + [b] for a, b in rows]
    r = 0
    for col in range(n):
        piv = next((i for i in range(r, len(mat)) if mat[i][col] % q), None)
        if piv is None:
            return None
        mat[r], mat[piv] = mat[piv], mat[r]
        inv = pow(mat[r][col], -1, q)
        mat[r] = [(x * inv) % q for x in mat[r]]
        for i in range(len(mat)):
            if i != r and mat[i][col]:
                f = mat[i][col]
                mat[i] = [(x - f * y) % q for x, y in zip(mat[i], mat[r])]
        r += 1
    return tuple(mat[i][n] for i in range(n))


def bits_of(k: int, width: int = 8):
    return [(k >> (width - 1 - i)) & 1 for i in range(width)]


def from_bits(bits):
    out = 0
    for b in bits:
        out = (out << 1) | b
    return out
