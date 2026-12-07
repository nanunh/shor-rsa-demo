"""Toy demonstration of breaking RSA with Shor's algorithm."""

from .rsa_toy import generate_keys, encrypt, decrypt, mod_inverse, is_prime
from .period import ClassicalOracle, SimulatedQuantum, brute_force_order
from .attack import shor_factor, break_rsa

__all__ = [
    "generate_keys", "encrypt", "decrypt", "mod_inverse", "is_prime",
    "ClassicalOracle", "SimulatedQuantum", "brute_force_order",
    "shor_factor", "break_rsa",
]
