"""Cycle-length finding (order finding): the ONE step of Shor's algorithm that needs a quantum computer.

Goal: given a and n, find the smallest r > 0 with a^r = 1 (mod n).

There is no quantum computer here, so this module offers two stand-ins:

* ClassicalOracle   - counts a^1, a^2, ... until it hits 1. Only possible
                      because n is tiny. It answers the question directly.

* SimulatedQuantum  - reproduces what a real quantum computer would OUTPUT:
                      a single noisy measurement y, from which the attacker
                      must recover r by classical post-processing
                      (continued fractions), with retries when the
                      measurement is unhelpful.

Honest caveat about SimulatedQuantum: a classical computer cannot produce
the quantum measurement statistics without knowing r, so the *device*
computes r internally to build them. The *attacker* code never sees that r;
it only receives (y, Q), exactly what a real device would hand back.
"""

from dataclasses import dataclass, field
from fractions import Fraction
from math import gcd
import random


def brute_force_order(a: int, n: int) -> int:
    """Smallest r > 0 with a^r = 1 (mod n). Takes up to ~n steps."""
    if gcd(a, n) != 1:
        raise ValueError("a must share no factor with n")
    r, v = 1, a % n
    while v != 1:
        v = (v * a) % n
        r += 1
    return r


class ClassicalOracle:
    """Level A: a black box that returns r directly."""

    name = "classical oracle (brute force stand-in for the quantum computer)"

    def __init__(self, log=print):
        self.log = log

    def find_period(self, a: int, n: int) -> int:
        r = brute_force_order(a, n)
        self.log(f"    [oracle] cycle length of {a}^x mod {n} is r = {r}")
        return r


def _peak_probabilities(ys, r: int, M: int, Q: int):
    """Probability of measuring each y after the QFT.

    After the output register is measured, the input register holds the comb
    x0, x0 + r, ..., x0 + (M - 1) r. After the QFT, the chance of reading y is

        P(y) = |sum_{j=0}^{M-1} exp(2*pi*i * j*r*y / Q)|^2 / (Q*M)
             = sin^2(pi*M*r*y/Q) / (sin^2(pi*r*y/Q) * Q*M)

    (x0 only adds a global phase, so it drops out.) This is a geometric
    series: it is large when r*y/Q is near a whole number, i.e. y near k*Q/r.
    """
    import numpy as np

    theta = np.pi * ((r * ys) % Q) / Q  # reduce first for float accuracy
    num = np.sin(M * theta) ** 2
    den = np.sin(theta) ** 2
    out = np.empty_like(theta)
    zero = den < 1e-30
    out[zero] = M * M  # limit when r*y/Q is an exact integer
    out[~zero] = num[~zero] / den[~zero]
    return out / (Q * M)


@dataclass
class SimulatedQuantum:
    """Level B: simulate the measurement a real quantum computer would return."""

    rng: random.Random = field(default_factory=random.Random)
    log: callable = print
    max_runs: int = 20
    name: str = "simulated quantum computer (measurement statistics of Shor's circuit)"

    # ---------- the "device": what happens inside the quantum computer ----------
    def _run_device(self, a: int, n: int):
        Q = 1
        while Q < n * n:  # Shor: choose Q = 2^q >= n^2
            Q *= 2
        r = brute_force_order(a, n)  # see module docstring: device-internal only

        # Measuring the output register picks a random value a^x0 mod n;
        # equivalently, x0 is uniform over 0..Q-1 reduced mod r.
        x0 = self.rng.randrange(Q) % r
        M = (Q - 1 - x0) // r + 1  # teeth in the comb x0, x0+r, ... < Q

        # Sample y from P(y), scanning Q in chunks to keep memory small.
        import numpy as np

        u = self.rng.random()
        acc = 0.0
        chunk = 1 << 20
        for start in range(0, Q, chunk):
            ys = np.arange(start, min(start + chunk, Q), dtype=np.int64)
            p = _peak_probabilities(ys, r, M, Q)
            s = float(p.sum())
            if acc + s >= u:
                idx = int(np.searchsorted(np.cumsum(p), u - acc))
                return int(ys[min(idx, len(ys) - 1)]), Q
            acc += s
        return Q - 1, Q  # floating-point leftovers

    # ---------- the attacker's classical post-processing ----------
    def find_period(self, a: int, n: int) -> int:
        candidate = 1
        for run in range(1, self.max_runs + 1):
            y, Q = self._run_device(a, n)
            frac = Fraction(y, Q).limit_denominator(n - 1)
            self.log(
                f"    [quantum run {run}] Q = 2^{Q.bit_length() - 1} = {Q:,}, "
                f"measured y = {y:,}"
            )
            self.log(
                f"        y/Q = {y / Q:.8f}  ->  continued fractions: {frac}  "
                f"->  candidate r = {frac.denominator}"
            )
            if frac.numerator == 0:
                self.log("        y = 0 carries no information; run again")
                continue
            # Combine runs: the true r is a multiple of every denominator seen.
            candidate = candidate * frac.denominator // gcd(candidate, frac.denominator)
            if pow(a, candidate, n) == 1:
                self.log(f"        check: {a}^{candidate} mod {n} = 1  -> cycle length r = {candidate}")
                return candidate
            self.log(
                f"        check: {a}^{candidate} mod {n} = {pow(a, candidate, n)} != 1 "
                f"(only a divisor of r); run again and combine (lcm)"
            )
        raise RuntimeError("cycle length not found; increase max_runs")
