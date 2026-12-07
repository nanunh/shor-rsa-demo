#!/usr/bin/env python3
"""Lattice encryption by hand: the idea behind ML-KEM, with tiny numbers.

    python rsa-lattice-2/code/learn/lwe_by_hand.py               # Bob sends the letter "A"
    python rsa-lattice-2/code/learn/lwe_by_hand.py --letter Q    # any letter
    python rsa-lattice-2/code/learn/lwe_by_hand.py --seed 3      # a different key

TEACHING CODE ONLY. Tiny numbers so every value can be checked by hand.
Do not use it to protect anything.
"""

import argparse
import random

from lattice_toy import (
    Params, bits_of, decrypt_bit, dot, encrypt_bit, from_bits, keygen, solve_mod,
)


def banner(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def fmt(vec):
    return "(" + ", ".join(f"{x:2d}" for x in vec) + ")"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--letter", default="A", help="the letter Bob sends (default A)")
    ap.add_argument("--seed", type=int, default=7, help="random seed, for repeatable runs")
    args = ap.parse_args(argv)
    rng = random.Random(args.seed)
    p = Params()
    q, half = p.q, p.q // 2

    banner("1. Alice makes her keys")
    pk, s, es = keygen(p, rng)
    print(f"  All arithmetic is mod {q}: numbers wrap around at {q}, like a clock.")
    print(f"  Alice's secret key is {p.n} numbers:  s = {fmt(s)}")
    print(f"  Her public key is {p.m} rows. Each row has {p.n} random numbers a, and one number")
    print("  b = (a . s + e) mod q, where e is a small error: -1, 0 or +1.")
    print("  (The e column is shown only for teaching. Alice throws it away.)\n")
    print(f"  row   a                   a . s mod {q}   e    b = public")
    for i, ((a, b), e) in enumerate(zip(pk.rows, es)):
        print(f"  {i}     {fmt(a)}    {dot(a, s, q):3d}           {e:+d}   {b:3d}")

    banner(f"2. Bob encrypts the letter '{args.letter}', one bit at a time")
    code = ord(args.letter)
    bits = bits_of(code)
    print(f"  '{args.letter}' is ASCII {code}, which is {''.join(map(str, bits))} in binary.")
    ct0, subset0 = encrypt_bit(bits[0], pk, rng)
    print(f"\n  Worked example, the first bit ({bits[0]}):")
    print(f"  Bob picks a random set of Alice's rows: {list(subset0)}.")
    print(f"  He adds up their a's to get u, and their b's to get v.")
    if bits[0]:
        print(f"  Because the bit is 1, he also adds q/2 = {half} to v.")
    print(f"  Ciphertext: u = {fmt(ct0.u)}, v = {ct0.v}")
    cts = [(ct0, subset0)] + [encrypt_bit(b, pk, rng) for b in bits[1:]]
    print(f"\n  He does the same for all {len(bits)} bits and sends the {len(bits)} ciphertexts.")

    banner("3. Alice decrypts")
    print("  For each ciphertext she computes v - u . s. The a's cancel out, leaving")
    print(f"  (the sum of the small errors) + (bit x {half}).")
    print(f"  Near 0 means the bit was 0. Near {half} (or -{half}) means it was 1.\n")
    print("  bit sent   v - u.s (between -48 and 48)   errors in it   bit read")
    out = []
    for b, (ct, subset) in zip(bits, cts):
        got, left = decrypt_bit(ct, s, q)
        noise = sum(es[i] for i in subset)
        out.append(got)
        print(f"  {b}          {left:4d}                            {noise:+d}             {got}")
    print(f"\n  Alice reads {''.join(map(str, out))} = {from_bits(out)} = '{chr(from_bits(out))}'.")

    banner("4. Eve tries to recover the secret")
    print(f"  Eve sees the public key: {p.m} equations a . s = b, with {p.n} unknowns.")
    print("  If there were no errors, school algebra (Gaussian elimination) would solve them.")
    guess = solve_mod(pk.rows, q, p.n)
    print(f"  Eve solves them anyway:  {fmt(guess) if guess else 'no solution'}")
    print(f"  Alice's real secret:     {fmt(s)}   -> {'MATCH' if guess == s else 'WRONG'}")
    clean = tuple((a, dot(a, s, q)) for a, _ in pk.rows)
    clean_guess = solve_mod(clean, q, p.n)
    print(f"  Remove the errors and solve again: {fmt(clean_guess) if clean_guess else 'no solution'}"
          f"  -> {'MATCH' if clean_guess == s else 'WRONG'}")
    if guess == s:
        exact = [i for i, (a, b) in enumerate(pk.rows) if dot(a, guess, q) == b]
        print(f"\n  Eve got lucky with this seed. Her algebra uses only {p.n} of the {p.m} equations,")
        print(f"  and those {p.n} happened to have error 0. (With this seed, {len(exact)} of the {p.m} rows")
        print(f"  have e = 0: rows {', '.join(map(str, exact))}.) With errors of -1, 0 or +1, that happens")
        print(f"  about 1 time in 3^{p.n} = {3 ** p.n}. In ML-KEM it would take hundreds of error-free")
        print("  equations at once, which never happens in practice. Try another --seed.\n")
    print("  The small errors are the whole defence. They turn easy algebra into a")
    print("  hard lattice problem: find the secret that fits every equation 'almost'.")

    banner("5. Why Shor's algorithm does not help Eve here")
    print("  Against RSA, Eve used a quantum computer to find the cycle length of a^x mod n:")
    print("  the powers repeat, and the length of the repeat reveals the primes.")
    print("  Nobody has found a way to turn this lattice problem into a cycle-finding problem,")
    print("  so the step that broke RSA has nothing to work on.")
    print("  The best published quantum attacks on lattices are only modestly faster than")
    print("  ordinary computers. This is the best current evidence, not a proof:")
    print("  see the caveat in TECHNICAL-BRIEF.md, section 10.")
    print(f"\n  This toy has {p.n} secret numbers mod {q}, so Eve could also just try all")
    print(f"  {q}^{p.n} = {q ** p.n:,} guesses. Real ML-KEM-768 has 768 secret numbers mod 3329,")
    print("  with errors from -2 to +2. Trying every guess is out of the question.")


if __name__ == "__main__":
    main()
