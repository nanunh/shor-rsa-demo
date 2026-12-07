"""Textbook RSA with small numbers.

Toy code for teaching only: no padding, tiny primes, not constant-time.
Never use this to protect real data.
"""

from dataclasses import dataclass
from math import gcd


def is_prime(k: int) -> bool:
    """Trial division. Fine for the small numbers used in this demo."""
    if k < 2:
        return False
    if k % 2 == 0:
        return k == 2
    f = 3
    while f * f <= k:
        if k % f == 0:
            return False
        f += 2
    return True


def egcd(a: int, b: int):
    """Extended Euclid: return (g, x, y) with a*x + b*y = g = gcd(a, b)."""
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y


def mod_inverse(e: int, m: int) -> int:
    """Return d with e*d = 1 (mod m). Raises ValueError if none exists."""
    g, x, _ = egcd(e, m)
    if g != 1:
        raise ValueError(f"{e} has no inverse mod {m} (gcd = {g})")
    return x % m


@dataclass(frozen=True)
class PublicKey:
    n: int
    e: int


@dataclass(frozen=True)
class PrivateKey:
    n: int
    d: int
    p: int
    q: int
    phi: int


def generate_keys(p: int, q: int, e: int = 17):
    """Alice's key generation, step by step (see README):

    1. n   = p * q
    2. phi = (p - 1)(q - 1)
    3. check gcd(e, phi) = 1
    4. d   = e^-1 mod phi
    """
    if not (is_prime(p) and is_prime(q)):
        raise ValueError("p and q must both be prime")
    if p == q:
        raise ValueError("p and q must be different")
    n = p * q
    phi = (p - 1) * (q - 1)
    if gcd(e, phi) != 1:
        raise ValueError(f"e = {e} shares a factor with phi = {phi}; pick another e")
    d = mod_inverse(e, phi)
    return PublicKey(n, e), PrivateKey(n, d, p, q, phi)


def encrypt(m: int, pub: PublicKey) -> int:
    if not 0 <= m < pub.n:
        raise ValueError(f"message must be in 0..{pub.n - 1}")
    return pow(m, pub.e, pub.n)


def decrypt(c: int, n: int, d: int) -> int:
    return pow(c, d, n)
