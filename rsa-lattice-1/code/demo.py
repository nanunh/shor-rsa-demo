#!/usr/bin/env python3
"""Break toy RSA with Shor's algorithm, start to finish.

    python rsa-lattice-1/code/demo.py                     # 61 x 53, simulated quantum step
    python rsa-lattice-1/code/demo.py --mode oracle       # quantum step as a black box (no numpy needed)
    python rsa-lattice-1/code/demo.py --a 2               # watch a bad choice of a get rejected
    python rsa-lattice-1/code/demo.py --p 7 --q 11 --m 9  # your own numbers
"""

import argparse
import random
import sys

from shor_rsa import (
    ClassicalOracle, SimulatedQuantum, break_rsa, decrypt, encrypt, generate_keys,
)


def as_char(k):
    """Describe k as an ASCII character, if it is a printable one."""
    return f"  (ASCII code for '{chr(k)}')" if 32 <= k < 127 else ""


def banner(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--p", type=int, default=61, help="Alice's first secret prime (default 61)")
    ap.add_argument("--q", type=int, default=53, help="Alice's second secret prime (default 53)")
    ap.add_argument("--e", type=int, default=17, help="public exponent (default 17)")
    ap.add_argument("--m", type=int, default=65, help="Bob's message, a number < n (default 65)")
    ap.add_argument("--a", type=int, default=3, help="Eve's first base a (default 3; 0 = random)")
    ap.add_argument("--mode", choices=["simulate", "oracle"], default="simulate",
                    help="how to stand in for the quantum computer (default simulate)")
    ap.add_argument("--seed", type=int, default=7, help="random seed, for repeatable runs")
    args = ap.parse_args(argv)
    rng = random.Random(args.seed)

    # ------------------------------------------------------------------ Alice
    banner("PART 1  ALICE generates her keys")
    pub, priv = generate_keys(args.p, args.q, args.e)
    print(f"  secret primes      p = {priv.p}, q = {priv.q}")
    print(f"  modulus            n = p x q = {priv.p} x {priv.q} = {pub.n}")
    print(f"  totient            phi = (p-1)(q-1) = {priv.p - 1} x {priv.q - 1} = {priv.phi}")
    print(f"  public exponent    e = {pub.e}   (gcd(e, phi) = 1)")
    print(f"  private exponent   d = e^-1 mod phi = {priv.d}   "
          f"(check: {pub.e} x {priv.d} = {pub.e * priv.d} = {(pub.e * priv.d) // priv.phi} x {priv.phi} + 1)")
    print(f"\n  PUBLISHED: public key (n, e) = ({pub.n}, {pub.e})")
    print(f"  KEPT SECRET: d = {priv.d} (and p, q, phi)")

    # ------------------------------------------------------------------ Bob
    banner("PART 2  BOB encrypts a message with Alice's public key")
    c = encrypt(args.m, pub)
    print(f"  message            m = {args.m}{as_char(args.m)}")
    print(f"  ciphertext         c = m^e mod n = {args.m}^{pub.e} mod {pub.n} = {c}")
    print(f"  (Alice can decrypt: c^d mod n = {c}^{priv.d} mod {pub.n} = {decrypt(c, pub.n, priv.d)})")

    # ------------------------------------------------------------------ Eve
    banner("PART 3  EVE attacks, knowing ONLY n, e and c")
    print(f"  Eve knows: n = {pub.n}, e = {pub.e}, c = {c}")
    print("  Eve does NOT know p, q, phi, d or m.")
    if args.mode == "oracle":
        finder = ClassicalOracle()
    else:
        try:
            import numpy  # noqa: F401
        except ImportError:
            sys.exit("--mode simulate needs numpy: pip install numpy  (or use --mode oracle)")
        finder = SimulatedQuantum(rng=rng)
    print(f"  Quantum step stand-in: {finder.name}")

    result = break_rsa(pub.n, pub.e, c, finder, rng, first_a=args.a or None)

    # ------------------------------------------------------------------ check
    banner("PART 4  CHECK")
    ok_d = result["d"] == priv.d
    ok_m = result["m"] == args.m
    print(f"  Eve's d = {result['d']}   Alice's d = {priv.d}   -> {'MATCH' if ok_d else 'DIFFERENT'}")
    print(f"  Eve's m = {result['m']}   Bob's m   = {args.m}   -> {'MATCH' if ok_m else 'DIFFERENT'}"
          f"{as_char(args.m)}")
    print("\n  Toy RSA key broken: the only step that needed a quantum computer was finding r."
          if ok_d and ok_m else "\n  Something went wrong.")
    return 0 if ok_d and ok_m else 1


if __name__ == "__main__":
    sys.exit(main())
