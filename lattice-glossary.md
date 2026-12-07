# Lattice Crypto Glossary (ML-KEM, ML-DSA & friends)

## Standards and algorithm names (NIST post-quantum)
- **PQC (Post-Quantum Cryptography)**: public-key cryptography built to resist attacks from quantum computers, which break RSA and ECC using Shor's algorithm.
- **ML-KEM (Module-Lattice Key Encapsulation Mechanism)**: NIST **FIPS 203** (Aug 2024). It is the standardized version of **CRYSTALS-Kyber** and is used for key exchange.
  - Parameter sets: **ML-KEM-512 / 768 / 1024**, at NIST security categories 1 / 3 / 5.
  - ML-KEM-768 sizes: encapsulation key 1184 B, decapsulation key 2400 B, ciphertext 1088 B, shared secret 32 B.
- **ML-DSA (Module-Lattice Digital Signature Algorithm)**: NIST **FIPS 204**. It is the standardized version of **CRYSTALS-Dilithium** and is used for signatures.
  - Parameter sets: **ML-DSA-44 / 65 / 87**, at categories 2 / 3 / 5.
  - ML-DSA-65 sizes: public key 1952 B, signature 3309 B.
- **FN-DSA (FFT-over-NTRU-Lattice DSA)**: the standardized version of **Falcon**, planned as **FIPS 206**. Its signatures are smaller than ML-DSA's, but it needs floating-point Gaussian sampling, which is hard to implement safely. ⚠️ Check whether FIPS 206 is final or still a draft before you cite it.
- **SLH-DSA (FIPS 205, from SPHINCS+)**: a hash-based signature scheme, **not lattice**. It often appears in the same lists.
- **HQC**: a code-based KEM, **not lattice**. NIST picked it in 2025 as a backup to ML-KEM.
- **Other lattice schemes**: FrodoKEM (plain LWE), NTRU / NTRU Prime (**sntrup761**, used in OpenSSH), and Saber (Module-LWR).

## Hard problems these schemes rely on
- **Lattice**: the set of all integer combinations of some basis vectors, which forms a regular grid of points in n dimensions.
- **SVP / CVP (Shortest Vector Problem / Closest Vector Problem)**: the basic hard lattice problems. SVP asks for the shortest nonzero lattice vector; CVP asks for the lattice point nearest a given target.
- **LWE (Learning With Errors)**: given `A` and `b = A·s + e` mod q, where `e` is a small random error, recover the secret `s`.
- **SIS (Short Integer Solution)**: find a short nonzero `z` with `A·z = 0` mod q. Signature security rests on this kind of problem.
- **Ring-LWE / Module-LWE (MLWE) / Module-SIS (MSIS)**:
  - Ring-LWE replaces the integer entries of LWE with polynomials.
  - Module-LWE and Module-SIS use small k×l matrices of polynomials. This is the "ML" (Module-Lattice) in ML-KEM and ML-DSA.
- **NTRU**: an older lattice problem built on quotient rings. Falcon is based on it.
- **Module rank (k)**: the matrix dimension in Module-LWE.
  - For ML-KEM, k = 2 / 3 / 4 for the 512 / 768 / 1024 sets.
  - Security goes up with k, while the polynomial ring stays fixed.

## Math building blocks
- **Polynomial ring R_q = Z_q[X]/(Xⁿ+1)**: polynomials with coefficients mod q, where Xⁿ wraps around to −1. Both standards use **n = 256**.
- **Modulus q**: **3329** in ML-KEM and **8380417** in ML-DSA.
- **NTT (Number Theoretic Transform)**: a fast Fourier transform done mod q. It makes polynomial multiplication fast.
- **Secret / error vectors (s, e)**: vectors of polynomials with small coefficients.
- **CBD (Centered Binomial Distribution)**: how ML-KEM samples small noise. The parameter **η** sets the width.
- **Seed expansion**: the public matrix **A** is generated from a 32-byte seed **ρ** using **SHAKE128**, so only the seed has to be sent.
- **SHAKE128 / SHAKE256, SHA3**: the hash functions and extendable-output functions (XOFs) used throughout both standards.

## ML-KEM terms
- **KEM operations**:
  - **KeyGen** produces the encapsulation key (ek) and decapsulation key (dk).
  - **Encaps(ek)** returns a ciphertext and a shared secret.
  - **Decaps(dk, ct)** recovers the same shared secret.
- **K-PKE**: the inner public-key encryption scheme that ML-KEM is built around. It is only IND-CPA secure.
- **FO transform (Fujisaki–Okamoto)**: turns the IND-CPA scheme into an **IND-CCA2** secure KEM by re-encrypting during decapsulation and checking the result.
- **Implicit rejection**: if a ciphertext is invalid, decapsulation returns a pseudorandom value (derived from the secret z) instead of an error.
- **Compression (d_u, d_v)**: dropping low-order bits of the ciphertext to make it smaller, at the cost of a little extra noise.
- **Decryption failure rate (DFR)**: the tiny chance that the noise is too large and decryption fails. For ML-KEM-768 it is about 2⁻¹⁶⁴.

## ML-DSA terms
- **Fiat–Shamir with Aborts**: the signing method. It turns an identification protocol into a signature scheme and retries whenever a candidate signature would leak information about the key.
- **Rejection sampling**: the abort check itself. A candidate `z = y + c·s₁` is thrown away if it falls outside safe bounds (**γ₁ − β**), so released signatures never reveal `s₁`.
- **Challenge polynomial c**: has exactly **τ** coefficients equal to ±1 and the rest 0.
- **HighBits / LowBits / Decompose**: functions that split each coefficient into a high part and a low part, controlled by **γ₂**.
- **Power2Round**: splits the public key value **t** into t₁ (published) and t₀ (kept in the secret key), which shrinks the public key.
- **Hints (MakeHint / UseHint, ω)**: a few bits in the signature that let the verifier correct for the missing t₀. **ω** is the maximum number of hint bits.
- **Hedged vs deterministic signing**: hedged signing mixes in fresh randomness; the deterministic variant does not.
- **Context string**: an optional label (up to 255 bytes) that separates signatures made for different applications.
- **HashML-DSA**: the pre-hash variant, which signs a hash of the message instead of the message itself.
- **EUF-CMA / SUF-CMA**: security goals for signatures. They mean an attacker cannot forge a signature on a new message, or (SUF) even a new signature on a message already signed.

## Security and attacks
- **NIST security categories 1–5**: a strength level compared with breaking AES-128 (category 1), SHA-256 collisions (category 2), AES-192 (category 3) or AES-256 (category 5).
- **LLL / BKZ**: lattice reduction algorithms. They are the main known attacks on these schemes.
- **Core-SVP hardness**: a standard way to estimate the cost of BKZ attacks. The **Lattice Estimator** is the tool usually used for this.
- **Side channels**: leaks through timing or power use. An example is **KyberSlash**, which leaked timing through a division. Implementations must be constant-time.

## Deployment terms
- **Hybrid key exchange**: combine a classical algorithm with a post-quantum one, so the connection stays safe if either holds. Examples include **X25519MLKEM768**, now the default in Chrome, Cloudflare and OpenSSL TLS, and **SecP256r1MLKEM768**.
- **HNDL (Harvest-Now-Decrypt-Later)**: attackers record encrypted traffic today and decrypt it once quantum computers exist. This is why key exchange is being migrated before signatures.
- **Crypto-agility**: designing systems so their algorithms can be swapped out.
- **CNSA 2.0**: the NSA's timeline for moving national security systems to ML-KEM-1024 and ML-DSA-87.

---
*Note: the names, FIPS numbers, parameter-set names, n, q and the sizes are standard facts. The DFR figure, FN-DSA/FIPS 206 status and deployment details are from memory, so verify them before publishing.*

---

# Deep Dive: ML-KEM (FIPS 203)

## What ML-KEM is
**ML-KEM (Module-Lattice-Based Key-Encapsulation Mechanism)** is NIST standard **FIPS 203**, published August 2024. It lets two parties agree on a shared **32-byte secret key** over a public channel. They then use that key with symmetric encryption such as AES-GCM. It replaces the RSA or ECDH key exchange step in protocols like TLS. It is the standardized version of **CRYSTALS-Kyber**.

A **KEM** is not encryption of a chosen message. It consists of three algorithms:
1. **KeyGen() → (ek, dk)**: produces the encapsulation key `ek` (public) and the decapsulation key `dk` (secret).
2. **Encaps(ek) → (K, c)**: the sender gets a random shared key `K` plus a ciphertext `c` to transmit.
3. **Decaps(dk, c) → K**: the receiver recovers the same `K`.

Security goal: **IND-CCA2**. An attacker who can ask for decapsulations of any ciphertext except the target still learns nothing about `K`. Security rests on the **Module-LWE** problem.

## The math setting
- **Ring:** R_q = Z_q[X]/(X²⁵⁶ + 1). Elements are polynomials of degree below 256 with coefficients mod q, and X²⁵⁶ is replaced by −1.
- **q = 3329.** It is prime, and 3329 = 13·256 + 1, so q ≡ 1 (mod 256). That means a 256th root of unity exists mod q (ζ = 17), which enables the **NTT** for fast multiplication. Because q is not ≡ 1 mod 512, X²⁵⁶+1 splits only into 128 quadratic factors (an "incomplete" NTT), not 256 linear ones.
- **Module rank k:** the scheme works with k-vectors and k×k matrices of ring elements.
- **Small noise:** sampled from the **centered binomial distribution CBD_η**: the sum of η coin flips minus the sum of η coin flips, giving values in [−η, η].

## Inner scheme: K-PKE (IND-CPA secure only)
**KeyGen**
1. Split a seed into `(ρ, σ)`.
2. Expand ρ with SHAKE128 into the public matrix **A** (k×k).
3. From σ, sample the secret **s** and error **e** from CBD_η₁.
4. Compute **t = A·s + e**. This is a Module-LWE sample: `t` looks random unless you know `s`.
5. Public key = `(t, ρ)`; secret key = `s`.

**Encrypt(ek, m, r)**, where m is 32 bytes = 256 bits and r is a random seed:
1. From r, sample **y** from CBD_η₁, and **e₁, e₂** from CBD_η₂.
2. **u = Aᵀ·y + e₁**
3. **v = tᵀ·y + e₂ + ⌈q/2⌋·m**. Each message bit becomes coefficient 0 or 1665.
4. Compress u to d_u bits and v to d_v bits per coefficient (lossy rounding). Ciphertext = `(u, v)`.

**Decrypt**
1. Compute **w = v − sᵀ·u**.
2. Round each coefficient: if it is closer to 1665 than to 0, the bit is 1; otherwise 0.

**Why decryption works.** Substitute t = As + e:

```
w = (As + e)ᵀy + e₂ + ⌈q/2⌋m − sᵀ(Aᵀy + e₁)
  = ⌈q/2⌋m + (eᵀy − sᵀe₁ + e₂ + compression error)
```

The `sᵀAᵀy` terms cancel exactly, because (As)ᵀy = sᵀAᵀy. Everything left over besides the message is a sum of products of small values. If every coefficient of that noise stays below q/4 ≈ 832 in absolute value, rounding recovers m exactly. Otherwise decryption fails, and the parameters make that astronomically unlikely.

## The full KEM: K-PKE plus the Fujisaki–Okamoto (FO) transform
Hash functions used: H = SHA3-256, G = SHA3-512, J = SHAKE256 (32-byte output).

**KeyGen**
1. Pick random 32-byte `d` and `z`.
2. Run K-PKE.KeyGen from `d`.
3. **ek** = `(t, ρ)`.
4. **dk** = `(s, ek, H(ek), z)`.

**Encaps(ek)**
1. Pick a random 32-byte `m`.
2. Compute `(K, r) = G(m ‖ H(ek))`.
3. Compute `c = K-PKE.Encrypt(ek, m, r)`.
4. Output `(K, c)`.

**Decaps(dk, c)**
1. `m' = K-PKE.Decrypt(s, c)`
2. `(K', r') = G(m' ‖ H(ek))`
3. Re-encrypt: `c' = K-PKE.Encrypt(ek, m', r')`.
4. If `c' == c`, return `K'`.
5. Otherwise return `J(z ‖ c)`. This is **implicit rejection**: a pseudorandom key and no error signal.

The key point is that encryption randomness `r` is derived from `m` and is not freshly random. That makes encryption deterministic, so the receiver can re-encrypt and check that the ciphertext was honestly formed. This check is what upgrades IND-CPA to IND-CCA2: a tampered ciphertext gets a useless key instead of leaking information. The comparison must be **constant-time**.

## Parameter sets and sizes (every number derived)

| | ML-KEM-512 | ML-KEM-768 | ML-KEM-1024 |
|---|---|---|---|
| k | 2 | 3 | 4 |
| η₁ / η₂ | 3 / 2 | 2 / 2 | 2 / 2 |
| d_u / d_v | 10 / 4 | 10 / 4 | 11 / 5 |
| NIST category | 1 (≈AES-128) | 3 (≈AES-192) | 5 (≈AES-256) |
| ek | 800 B | 1184 B | 1568 B |
| dk | 1632 B | 2400 B | 3168 B |
| ciphertext | 768 B | 1088 B | 1568 B |
| shared key | 32 B | 32 B | 32 B |

How each size is computed:
- **One polynomial stored in full:** 256 coefficients × 12 bits (since 3329 < 2¹² = 4096) = 3072 bits = **384 B**.
- **ek** = 384·k + 32 (the seed ρ). For k=3: 1152 + 32 = **1184**.
- **dk** = 384·k (s) + ek + 32 (H(ek)) + 32 (z). For k=3: 1152 + 1184 + 64 = **2400**.
- **ciphertext** = 256·(k·d_u + d_v)/8 = 32·(k·d_u + d_v). For k=3: 32·(30 + 4) = **1088**. For k=4: 32·(44 + 5) = **1568**.

## Differences from round-3 Kyber
- FIPS 203 removed Kyber's hashing of `m` in Encaps.
- It no longer hashes the ciphertext into K.
- It adds domain separation by `k` in KeyGen: G(d ‖ k).
- It requires input validation: ek coefficients must be < q, and the H(ek) stored in dk must match.

As a result, Kyber and ML-KEM outputs are **not interoperable**.

## How sure I am
- **From the standard, confident:** n, q, k, η, d_u/d_v, the sizes (they all check by the arithmetic above), the algorithm structure, and the hash function assignments.
- **Own derivation:** the correctness algebra and the q ≡ 1 mod 256 explanation of the NTT.
- **From memory, not re-checked:** the decryption-failure probabilities, roughly 2⁻¹³⁹ / 2⁻¹⁶⁵ / 2⁻¹⁷⁵ for 512 / 768 / 1024. These come from the Kyber spec, so verify them before citing.
