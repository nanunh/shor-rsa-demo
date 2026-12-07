# Lattice Crypto Glossary (ML-KEM, ML-DSA & friends)

Each entry starts with **what kind of thing** the term is (an algorithm, a document, a math problem, a number, a function, a security property and so on), then explains it. Any term used inside an entry is explained there in a few words, or points to the entry that explains it ("see *Lattice*").

## Standards and algorithm names (NIST post-quantum)

- **PQC (Post-Quantum Cryptography)**
  *What it is:* a **field of cryptography**, not a single algorithm. It covers new **public-key** methods (methods where one key is published and a matching key is kept private, as in RSA and **ECC**, elliptic-curve cryptography) designed to stay safe against quantum computers. RSA and ECC are not: **Shor's algorithm**, a method for quantum computers, finds the hidden repeating pattern that both rely on and so recovers their private keys. Post-quantum algorithms run on ordinary computers today; only the attacker is imagined to have a quantum computer.

- **NIST**
  *What it is:* an **organization**, the US National Institute of Standards and Technology. From 2016 it ran an open, worldwide competition to choose post-quantum algorithms, and it publishes the winners as FIPS standards (see *FIPS 203*).

- **ML-KEM (Module-Lattice Key Encapsulation Mechanism)**
  *What it is:* an **algorithm**, a fixed recipe that two computers follow to agree on a secret key over a network that anyone can watch. It is not a key or a file itself: it *produces* keys. It has three steps:
  1. The receiver makes a key pair: a public key to share and a private key to keep.
  2. The sender uses the public key to create a fresh secret, plus a locked copy of it called the **ciphertext** (scrambled data that only the private key can open).
  3. The receiver opens the ciphertext with the private key and gets the same secret.

  A **key encapsulation mechanism (KEM)** is the general name for any algorithm with these three steps. "Module-lattice" names the math it relies on (see *Lattice* and *Module-LWE*). It is defined in **FIPS 203** (August 2024). Before standardization it was a research design called **CRYSTALS-Kyber**, submitted to NIST's competition; ML-KEM is Kyber with small changes made during that process. In OpenSSL you use it by naming it, as in `openssl genpkey -algorithm ML-KEM-768`.
  - **Parameter sets ML-KEM-512 / 768 / 1024:** three named versions of the same algorithm with different internal sizes. Bigger means stronger and larger keys. They meet NIST security categories 1 / 3 / 5 (see *NIST security categories*). ML-KEM-768 is the usual choice.
  - **ML-KEM-768 sizes:** the public key (which the standard calls the **encapsulation key**) is 1,184 bytes; the private key (the **decapsulation key**) is 2,400 bytes; the ciphertext is 1,088 bytes; and the shared secret is 32 bytes.

- **FIPS 203**
  *What it is:* a **document**. FIPS stands for Federal Information Processing Standard, the official rule books NIST publishes for US government computing. FIPS 203 defines ML-KEM exactly, down to every number and byte. When a product says it "supports FIPS 203", it means its ML-KEM follows this document, so it works with every other product that does. FIPS 204 and FIPS 205 do the same for ML-DSA and SLH-DSA.

- **Shared secret**
  *What it is:* a **value**, 32 bytes (256 bits) that look random and that both sides hold after ML-KEM finishes. It is not used to encrypt data directly. It is turned into a **symmetric key**, a single key that both sides use to lock and unlock the actual data, for example with **AES** (the standard fast cipher for bulk data).

- **ML-DSA (Module-Lattice Digital Signature Algorithm)**
  *What it is:* an **algorithm** for making and checking **digital signatures**. A digital signature is a block of data attached to a message or file that proves two things: who made it (only the holder of the private key could have), and that it has not changed since. Anyone with the matching public key can check it. ML-DSA is the lattice-based replacement for RSA and ECC signatures, defined in **FIPS 204**. Before standardization it was the research design **CRYSTALS-Dilithium**.
  - **Parameter sets ML-DSA-44 / 65 / 87:** three named versions with different internal sizes, meeting NIST security categories 2 / 3 / 5. ML-DSA-65 is the usual choice.
  - **ML-DSA-65 sizes:** public key 1,952 bytes, signature 3,309 bytes.

- **FN-DSA (FFT-over-NTRU-Lattice Digital Signature Algorithm)**
  *What it is:* an **algorithm** for digital signatures, the standardized version of the research design **Falcon**, planned as **FIPS 206**. "FFT" is the Fast Fourier Transform, a fast way to multiply long polynomials (see *NTT*); "NTRU" is the lattice family it is built on (see *NTRU*). Its signatures are smaller than ML-DSA's. The catch is that signing needs **floating-point** arithmetic (numbers with fractions, which different processors can round slightly differently) and random sampling from a **Gaussian** (bell-curve) distribution, and both are hard to implement without leaking the key through timing (see *Side channels*). ⚠️ Check whether FIPS 206 is final or still a draft before citing it.

- **SLH-DSA (Stateless Hash-based Digital Signature Algorithm)**
  *What it is:* an **algorithm** for digital signatures, defined in **FIPS 205**, from the research design **SPHINCS+**. It is **not** lattice-based: it is built only from **hash functions** (functions that turn any data into a short fixed-size fingerprint that cannot be reversed). That makes it the conservative backup: if a flaw were found in lattice math, SLH-DSA would be unaffected. "Stateless" means the signer does not have to keep count of how many signatures it has made, unlike older hash-based schemes. The price is size and speed: its smallest signature is 7,856 bytes.

- **HQC (Hamming Quasi-Cyclic)**
  *What it is:* an **algorithm**, a key encapsulation mechanism (the same job as ML-KEM) built on different math: **error-correcting codes**, the math used to repair data damaged in transmission. It hides a secret by adding deliberate errors that only the private-key holder can remove. It is **not** lattice-based. NIST selected it in March 2025 as a backup to ML-KEM, so that a key-exchange standard on different math exists if lattices ever fail. Its standard is not yet published.

- **Other lattice schemes** (names you may meet; none is a NIST standard)
  - **FrodoKEM:** a key encapsulation mechanism built on plain LWE (see *LWE*), without the polynomial shortcuts that ML-KEM uses. It is slower and has much larger keys, but relies on fewer assumptions, so some European agencies recommend it as a conservative choice.
  - **NTRU / NTRU Prime:** an older lattice family (see *NTRU*). **sntrup761** is an NTRU Prime key encapsulation mechanism that OpenSSH combined with X25519 (as `sntrup761x25519-sha512`) as its post-quantum key exchange before ML-KEM was standardized.
  - **Saber:** a key encapsulation mechanism built on **Module-LWR** (Module Learning With Rounding), a variant of Module-LWE in which the error comes from rounding numbers instead of adding random noise. It reached the final round of NIST's competition but was not chosen.

## Hard problems these schemes rely on

- **Lattice**
  *What it is:* a **geometric object**: a regular grid of points that repeats forever in every direction. It is built by taking a few starting arrows (the **basis vectors**) and adding them together in every whole-number combination. In two dimensions it looks like a slanted tiling. Cryptography uses lattices in hundreds of dimensions, where the grid is impossible to picture and very hard to search.

- **SVP / CVP (Shortest Vector Problem / Closest Vector Problem)**
  *What they are:* the two basic **math problems** on a lattice. **SVP** asks for the grid point closest to the origin (other than the origin itself). **CVP** asks, for any given point in space, which grid point is nearest to it. Both are easy in two dimensions and believed to be very hard in hundreds, even for quantum computers. LWE and SIS (below) are disguised versions of them.

- **LWE (Learning With Errors)**
  *What it is:* a **math problem**, not code and not a key. ML-KEM is designed so that breaking it would mean solving (a version of) this problem, and no fast way to solve it is known, even for quantum computers. In plain terms: you are given many equations that each have a small random error added, and you must find the hidden numbers they were built from. Without the errors, ordinary school algebra solves them. With the errors, nobody knows an efficient method.
  In symbols: given a table of numbers `A` and the results `b = A·s + e` (mod q), find the secret list `s`. Here `e` is the small error, and "mod q" means the arithmetic wraps around at q (see *Modulus q*).

- **SIS (Short Integer Solution)**
  *What it is:* a **math problem**, the partner of LWE that signatures rely on. Given a table of numbers `A`, find a list `z` of **small** whole numbers, not all zero, such that `A·z = 0` (mod q). Finding *some* solution is easy algebra; finding one made only of small numbers is believed to be hard. Forging an ML-DSA signature would amount to solving a version of it.

- **Ring-LWE / Module-LWE (MLWE) / Module-SIS (MSIS)**
  *What they are:* **variants of LWE and SIS** that use polynomials in place of single numbers. A **polynomial** here is an expression such as 3 + 5X + 2X², which the computer stores simply as its list of coefficients (3, 5, 2).
  - **Ring-LWE** makes every entry of the table a polynomial of 256 coefficients, so one entry carries 256 numbers. This shrinks keys and speeds things up, at the cost of extra structure in the problem.
  - **Module-LWE** and **Module-SIS** use a small table (a k × l matrix) of such polynomials: a middle ground between plain LWE and Ring-LWE. This is the "ML" (Module-Lattice) in ML-KEM and ML-DSA.

- **NTRU**
  *What it is:* a **lattice-based design and problem family**, first presented in 1996, older than LWE. It works with arithmetic on polynomials where only the remainder after dividing by a fixed polynomial is kept (a **quotient ring**, see *Polynomial ring*). Falcon (FN-DSA) and NTRU Prime are built on it.

- **Module rank (k)**
  *What it is:* a **number** in each parameter set: the size of the table of polynomials in Module-LWE. ML-KEM uses k = 2 / 3 / 4 for its 512 / 768 / 1024 sets. A larger k means bigger keys and more security, while the polynomials themselves stay the same, so one piece of code serves all three sets.

## Math building blocks

- **Polynomial ring R_q = Z_q[X]/(Xⁿ+1)**
  *What it is:* the **number system** that ML-KEM and ML-DSA compute in. Each element is a polynomial with n = **256** coefficients, and each coefficient is a whole number mod q (see *Modulus q*). When two polynomials are multiplied, any X²⁵⁶ is replaced by −1, so the result always stays 256 coefficients long.

- **Modulus q**
  *What it is:* a **fixed number** written into each standard. All arithmetic in the scheme wraps around at q, the way a clock wraps around at 12: with q = 3329, the sum 3,000 + 500 gives 171, not 3,500. ML-KEM uses q = **3329** and ML-DSA uses q = **8380417**. Small, fixed values keep the numbers short and the arithmetic fast.

- **NTT (Number Theoretic Transform)**
  *What it is:* an **algorithm**, a calculation shortcut. It is a version of the Fast Fourier Transform that works with whole numbers mod q, and it makes multiplying two polynomials fast: roughly 256 × 8 steps instead of 256 × 256. It adds speed, not security.

- **Secret and error vectors (s, e)**
  *What they are:* **values**: lists of polynomials whose coefficients are all small (for example between −2 and 2). **s** is the heart of the private key. **e** is the noise added to hide it, as in LWE.

- **CBD (Centered Binomial Distribution)**
  *What it is:* a **method for picking random small numbers**, used by ML-KEM to make s and e. Flip 2η coins, count the heads in the first half, and subtract the heads in the second half. The result lies between −η and +η and is usually close to 0. **η** (eta) is a number in each parameter set; ML-KEM-768 uses η = 2.

- **Seed expansion**
  *What it is:* a **space-saving technique**. The public table **A** is large (for ML-KEM-768, 9 polynomials of 256 coefficients each), so instead of sending it, the key holder sends a 32-byte random **seed** called **ρ** (rho). Both sides feed ρ into SHAKE128 (below) and regenerate exactly the same A.

- **SHA-3, SHAKE128 / SHAKE256**
  *What they are:* **hash functions** (fingerprint functions; see *SLH-DSA*) from the SHA-3 standard, FIPS 202. SHAKE128 and SHAKE256 are **extendable-output functions (XOFs)**: hash functions that can produce as many output bytes as you ask for. Both standards use them to turn short seeds into long streams of random-looking numbers, such as the table A and the noise.

## ML-KEM terms

- **KEM operations (KeyGen, Encaps, Decaps)**
  *What they are:* the **three functions** that make up ML-KEM, one for each step described under *ML-KEM*.
  - **KeyGen** makes the key pair: the encapsulation key **ek** (the public key) and the decapsulation key **dk** (the private key).
  - **Encaps(ek)**, short for encapsulate, is run by the sender. It returns a ciphertext **ct** and a shared secret.
  - **Decaps(dk, ct)**, short for decapsulate, is run by the receiver. It returns the same shared secret.

  In OpenSSL these are `openssl genpkey`, `openssl pkeyutl -encap` and `openssl pkeyutl -decap`.

- **K-PKE**
  *What it is:* an **inner algorithm**: a basic public-key encryption scheme that locks a 32-byte message under a public key. ML-KEM is built around it and never uses it alone, because on its own it is only **IND-CPA** secure ("indistinguishable under chosen-plaintext attack"): safe against an attacker who only watches, but not against one who sends tampered ciphertexts. The FO transform (below) closes that gap.

- **FO transform (Fujisaki–Okamoto, after its two inventors)**
  *What it is:* a **construction step**, a standard way of wrapping a basic encryption scheme to make it safe against active attackers. It is part of how ML-KEM is built, not something you configure.
  - **The weakness it fixes.** K-PKE is only safe against an attacker who *watches*. An attacker who sends deliberately *tampered* ciphertexts and studies how the receiver reacts could learn the private key bit by bit.
  - **How it fixes it.** When the receiver opens a ciphertext (decapsulation), it re-runs the sender's locking step itself and checks that it gets exactly the same ciphertext. Any tampered ciphertext fails this check, and the receiver reveals nothing useful.
  - **The result.** The scheme is safe even against that tampering attacker (the security level called **IND-CCA2**, "indistinguishable under adaptive chosen-ciphertext attack").

- **Implicit rejection**
  *What it is:* a **behaviour** of decapsulation. When a ciphertext fails the FO check, ML-KEM does not report an error. It returns a random-looking secret, computed from a hidden value **z** stored in the private key. The connection then fails later, because the two sides hold different secrets, but the attacker learns nothing from the reply, since error messages and their timing could otherwise leak information.

- **Compression (d_u, d_v)**
  *What it is:* a **size-saving technique**: dropping the least important bits of each number in the ciphertext. The ciphertext has two parts, called **u** and **v**; **d_u** and **d_v** are the number of bits kept per coefficient in each (10 and 4 in ML-KEM-768). This makes the ciphertext smaller, 256 × (3 × 10 + 4) / 8 = 1,088 bytes for ML-KEM-768, at the cost of a little extra rounding noise.

- **Decryption failure rate (DFR)**
  *What it is:* a **probability**: the chance that an honest decapsulation gets the wrong secret because the noise happened to add up too large. For ML-KEM-768 it is about 2⁻¹⁶⁴, roughly 1 in 10⁴⁹, so it never happens in practice.

## ML-DSA terms

- **Fiat–Shamir with Aborts**
  *What it is:* the **signing method** (a design pattern) behind ML-DSA, in two parts.
  - **Fiat–Shamir** (after its inventors) turns an **identification protocol**, a conversation in which a prover answers a verifier's random challenge to show they know a secret, into a signature. It does this by replacing the verifier's random challenge with a hash of the message, so no conversation is needed.
  - **"With aborts"** means the signer throws away any attempt whose output could leak information about the private key, and tries again with fresh randomness. Signing therefore takes a few attempts on average.

- **Rejection sampling**
  *What it is:* the **check that decides each abort**. The signer computes a candidate `z = y + c·s₁`, where **y** is a random mask, **c** is the challenge (below) and **s₁** is part of the private key. If any coefficient of z is larger than **γ₁ − β**, the candidate is thrown away. **γ₁** (gamma 1) is the range of the random mask (2¹⁹ in ML-DSA-65), and **β** (beta) is the largest that c·s₁ can be (196 in ML-DSA-65). The result is that every published z looks the same whatever the private key is.

- **Challenge polynomial c**
  *What it is:* a **value** computed during signing from a hash of the message. It is a polynomial with exactly **τ** (tau) coefficients equal to +1 or −1 and the rest 0; ML-DSA-65 uses τ = 49. Keeping it sparse keeps c·s₁ small.

- **HighBits / LowBits / Decompose**
  *What they are:* **functions** that split each number into a coarse high part and a small low part, like splitting 1,234 into "12 hundreds" and "34". The size of the split is set by **γ₂** (gamma 2). The signer and verifier compare only the high parts, so small differences in the low parts do not matter.

- **Power2Round**
  *What it is:* a **function** used when making keys. It splits each coefficient of the public value **t** into **t₁**, the top bits, which are published in the public key, and **t₀**, the bottom 13 bits, which are kept in the private key. This makes the public key much smaller.

- **Hints (MakeHint / UseHint, ω)**
  *What they are:* a few **bits inside the signature**. Because the verifier never sees t₀, its high parts can occasionally come out one step off; the hints tell it exactly where to correct. MakeHint creates them when signing and UseHint applies them when verifying. **ω** (omega) is the maximum number of hint bits allowed (55 in ML-DSA-65).

- **Hedged vs deterministic signing**
  *What they are:* the **two signing modes**. **Hedged** signing (the default) mixes 32 fresh random bytes into each signature, so signing the same message twice gives two different signatures; this helps against attacks that disturb the hardware during signing. **Deterministic** signing uses no fresh randomness, so the same message always gives the same signature; it is for devices with no good source of randomness.

- **Context string**
  *What it is:* an **optional label** of up to 255 bytes that is included in what gets signed. It keeps signatures made for different purposes apart: a signature made with the label "email" will not verify where the label "firmware" is expected.

- **HashML-DSA**
  *What it is:* a **variant of ML-DSA** that signs a hash (fingerprint) of the message instead of the message itself. It is useful for very large files, or when the signing device, such as a hardware security module, only receives the hash. Its signatures are not interchangeable with plain ML-DSA signatures.

- **EUF-CMA / SUF-CMA**
  *What they are:* **security definitions**, the standard yardsticks for a signature scheme. **EUF-CMA** (existential unforgeability under chosen-message attack) means: even after seeing valid signatures on messages of their own choice, an attacker cannot produce a valid signature on any new message. **SUF-CMA** ("strong") adds: nor can they produce a second, different valid signature on a message that was already signed. ML-DSA aims for SUF-CMA.

## Security and attacks

- **NIST security categories 1–5**
  *What they are:* a **rating scale** for strength. Each category means that breaking the algorithm takes at least as much work as a reference attack: 1, recovering an **AES-128** key by trying every key; 2, finding a **collision** in SHA-256 (two different inputs with the same fingerprint); 3, recovering an AES-192 key; 4, finding a SHA-384 collision; 5, recovering an AES-256 key. ML-KEM-768 and ML-DSA-65 are category 3.

- **LLL / BKZ**
  *What they are:* **algorithms** for **lattice reduction**: they turn a lattice's long, skewed basis arrows into shorter, straighter ones, which brings short vectors into view (see *SVP*). **LLL** (Lenstra–Lenstra–Lovász, 1982) is fast but weak. **BKZ** (Block Korkine–Zolotarev) is stronger, and its cost rises steeply with its "block size". They are the main known attacks, and the parameter sets are chosen so that the BKZ needed to break them is far beyond any computer.

- **Core-SVP hardness**
  *What it is:* an **estimation method**: it counts only the cost of the single hardest step of a BKZ attack and ignores everything else, giving a cautious security figure in bits. The **Lattice Estimator** is open-source software that computes these figures for a given parameter set.

- **Side channels**
  *What they are:* a **class of attack** that learns secrets not from the math but from how the code behaves physically: how long it takes, how much power it draws, or what it radiates. **KyberSlash** (2023–24) was one: several Kyber implementations used a division whose running time depended on secret data, so the key could be recovered by timing. The defence is **constant-time** code, whose timing does not depend on any secret.

## Deployment terms

- **Hybrid key exchange**
  *What it is:* a **deployment practice**: run a classical key exchange and ML-KEM together and combine both secrets, so an attacker has to break both. The classical half is usually **X25519** (key exchange on the elliptic curve Curve25519) or **P-256** (a NIST elliptic curve, also called secp256r1). **X25519MLKEM768** is the name of the hybrid in **TLS**, the protocol behind HTTPS (defined in RFC 10024); it is the default in Chrome, Cloudflare and OpenSSL 3.5. **SecP256r1MLKEM768** is the same idea with P-256.

- **HNDL (Harvest Now, Decrypt Later)**
  *What it is:* a **threat**: attackers record encrypted traffic today and keep it until a quantum computer can break the key exchange and decrypt it. This is why key exchange is being moved to post-quantum methods before signatures: a signature only has to resist forgery while it is still trusted.

- **Crypto-agility**
  *What it is:* a **design principle**: build systems so that their algorithms can be replaced by a configuration change rather than a rewrite. In practice that means not hard-coding algorithm names or key sizes, and leaving room for larger keys and signatures.

- **CNSA 2.0 (Commercial National Security Algorithm Suite 2.0)**
  *What it is:* a **policy** from the US National Security Agency (NSA), published in 2022: the list of algorithms required for US national security systems, with deadlines for moving to them. It requires the strongest parameter sets, ML-KEM-1024 and ML-DSA-87.

---
*Note: the names, FIPS numbers, parameter-set names, n, q, the sizes and the ML-KEM-768 and ML-DSA-65 parameters (k, η, d_u, d_v, τ, ω, γ₁, β, 13 dropped bits) are standard facts; the parameters were checked against the kyber-py and dilithium-py implementations. The DFR figure, FN-DSA/FIPS 206 status, FrodoKEM recommendations and deployment details are from memory, so verify them before publishing.*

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
