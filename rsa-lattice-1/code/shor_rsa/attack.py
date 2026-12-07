"""Eve's attack: Shor's algorithm around a cycle-length finder.

The function signature is the point: Eve gets ONLY the public key (n, e)
and the ciphertext c. Everything else she must work out herself.
"""

from math import gcd
import random

from .rsa_toy import mod_inverse, decrypt


def shor_factor(n: int, period_finder, rng: random.Random, log=print, first_a=None, max_tries=20):
    """Factor n using a cycle-length finder. Returns (p, q).

    Steps (only step 2 is quantum):
      1. pick a; if gcd(a, n) > 1 we found a factor by luck
      2. r = cycle length of a^x mod n                <- QUANTUM
      3. need r even and a^(r/2) != -1 (mod n), else pick a new a
      4. p = gcd(a^(r/2) - 1, n), q = gcd(a^(r/2) + 1, n)
    """
    for attempt in range(1, max_tries + 1):
        a = first_a if (attempt == 1 and first_a is not None) else rng.randrange(2, n - 1)
        log(f"\n  Attempt {attempt}: a = {a}")

        g = gcd(a, n)
        log(f"  Step 1 (classical): gcd({a}, {n}) = {g}")
        if g != 1:
            log("    lucky: a already shares a factor with n")
            return g, n // g

        log(f"  Step 2 (QUANTUM):   find the cycle length r of {a}^x mod {n}")
        r = period_finder.find_period(a, n)

        log(f"  Step 3 (classical): is r = {r} usable?")
        if r % 2 == 1:
            log(f"    r is odd, so a^(r/2) is not a whole power; pick a new a")
            continue
        h = pow(a, r // 2, n)
        log(f"    a^(r/2) = {a}^{r // 2} mod {n} = {h}")
        if h == n - 1:
            log(f"    {h} = -1 (mod {n}), so a^(r/2) + 1 is a multiple of n and the gcds")
            log("    would only return 1 and n; pick a new a")
            continue

        p, q = gcd(h - 1, n), gcd(h + 1, n)
        log(f"  Step 4 (classical): gcd({h} - 1, {n}) = gcd({h - 1}, {n}) = {p}")
        log(f"                      gcd({h} + 1, {n}) = gcd({h + 1}, {n}) = {q}")
        log(f"    {p} x {q} = {p * q}")
        return p, q
    raise RuntimeError("no factor found; increase max_tries")


def break_rsa(n: int, e: int, c: int, period_finder, rng: random.Random, log=print, first_a=None):
    """Recover the private key and the message from (n, e, c) alone."""
    p, q = shor_factor(n, period_finder, rng, log=log, first_a=first_a)
    phi = (p - 1) * (q - 1)
    d = mod_inverse(e, phi)
    log(f"\n  Step 5 (classical): rebuild the private key exactly as Alice did")
    log(f"    phi = ({p} - 1)({q} - 1) = {p - 1} x {q - 1} = {phi}")
    log(f"    d   = {e}^-1 mod {phi} = {d}    (check: {e} x {d} = {e * d} = {(e * d) // phi} x {phi} + 1)")
    m = decrypt(c, n, d)
    log(f"  Step 6 (classical): decrypt  m = c^d mod n = {c}^{d} mod {n} = {m}")
    return {"p": p, "q": q, "phi": phi, "d": d, "m": m}
