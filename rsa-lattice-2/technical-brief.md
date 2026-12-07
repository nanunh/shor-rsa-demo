# Technical Brief 2: Why lattices survive Shor

*Companion to the LinkedIn article "RSA hides a pattern a quantum computer can find. Its replacement doesn't." (Executive brief, part 2, December 2026; link to be added once it is published.)*

This brief is the in-depth version of the article, for security and IT teams. It follows the article section by section, so that anyone who reads a point in the article can find its full explanation here. The programs it refers to are in this folder and run in a few seconds on any laptop (see [the guide's README](code/README.md#learn-run-the-demos)).

Claims are labelled the same way as in the first [Technical Brief](../TECHNICAL-BRIEF.md): **[Confirmed]** means a primary source confirms it, **[Reported]** means a credible source reported it, and **[Our estimate]** is our own judgement.

## Contents

1. [Bottom line](#1-bottom-line)
2. [RSA's weakness is a hidden pattern](#2-rsas-weakness-is-a-hidden-pattern)
3. [The replacement hides its secret in noise](#3-the-replacement-hides-its-secret-in-noise)
4. [The honest caveat](#4-the-honest-caveat)
5. [What the switch costs](#5-what-the-switch-costs)
6. [Three things to do this quarter](#6-three-things-to-do-this-quarter)
7. [The new algorithms at a glance](#7-the-new-algorithms-at-a-glance)
8. [Sources](#8-sources)

## 1. Bottom line

- RSA and elliptic-curve encryption fall to Shor's algorithm because each hides a repeating pattern, and finding the length of that pattern gives away the private key.
- The replacements, ML-KEM ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)) and ML-DSA ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)), hide their secret in a set of equations that each carry a small random error. Without the errors the equations are easy to solve; with them, no fast method is known, on ordinary or quantum computers.
- That is strong evidence, not a proof, which is why the new methods are being deployed in **hybrid** mode alongside the old ones.
- The main practical cost is size. The lattice keys and signatures are 3 to 18 times larger than RSA-2048 and 24 to 81 times larger than elliptic-curve ones, and the problems this causes show up in network equipment and hardware, not in the algorithms themselves.

## 2. RSA's weakness is a hidden pattern

*Article: "RSA's weakness is a hidden pattern."*

An RSA public key contains a large number n, which is the product of two secret primes. Anyone who finds the two primes can rebuild the private key. Section 4 of the [first Technical Brief](../TECHNICAL-BRIEF.md#4-how-shors-algorithm-breaks-rsa) explains the attack in full; here is the short version with the textbook key n = 3233 = 61 × 53.

Pick a number, say 3, and compute 3^1, 3^2, 3^3 and so on, keeping only the remainder after dividing by 3233 each time. The remainders eventually repeat, and for 3 the repeat comes every 260 steps: 260 is the **cycle length** (mathematicians call it the *order*). Half of 260 is 130, and 3^130 leaves a remainder of 794. The two numbers either side of it, 793 and 795, each share one of the secret primes with 3233: the greatest common divisor of 793 and 3233 is 61, and that of 795 and 3233 is 53. Both primes are found. [Confirmed: run `python rsa-lattice-1/code/demo.py` from the top of the repository, or check the numbers by hand.]

Every step of that calculation is fast on an ordinary computer except one: finding the cycle length when n has 617 digits instead of 4. That step is what Peter Shor showed a quantum computer can do quickly, because a quantum computer can work on all the powers at once and then use interference (the quantum Fourier transform) to make the repeat length stand out.

Elliptic-curve encryption (X25519, Ed25519, P-256) has the same kind of weakness. Its private key is hidden in a repeating structure too, and [a variant of Shor's algorithm](https://en.wikipedia.org/wiki/Shor%27s_algorithm) finds it. [Confirmed]

In mathematical terms, both attacks solve a **hidden subgroup problem** in a commutative group: the secret is the "shape" of a repeating structure, and quantum computers are good at finding repeating structures in commutative groups ([Wikipedia: Hidden subgroup problem](https://en.wikipedia.org/wiki/Hidden_subgroup_problem)). [Confirmed] This matters for the next section.

## 3. The replacement hides its secret in noise

*Article: "The replacement hides its secret in noise."*

### The idea: learning with errors

ML-KEM and ML-DSA are built on a problem called **learning with errors**, introduced by Oded Regev in 2005 ([Wikipedia: Learning with errors](https://en.wikipedia.org/wiki/Learning_with_errors)). [Confirmed] The secret is a list of numbers. The public key is a set of equations involving that secret, but every equation has a small random error added, so none of them is exactly true.

### Walk-through: `lwe_by_hand.py`

The program [`lwe_by_hand.py`](code/learn/lwe_by_hand.py) runs the scheme with numbers small enough to check by hand. All arithmetic is **mod 97**: numbers wrap around at 97, like a clock. The values below are from the default run (`python rsa-lattice-2/code/learn/lwe_by_hand.py`).

**Alice's keys.** Alice's secret is four numbers, s = (41, 19, 50, 83). Her public key is eight rows. Each row has four random numbers a, and one number b = (a · s + e) mod 97, where a · s means multiplying the a's by the matching secret numbers and adding them up, and e is a small error of −1, 0 or +1:

| Row | a | a · s mod 97 | Error e | b (public) |
|---|---|---|---|---|
| 0 | (27, 4, 11, 55) | 90 | −1 | 89 |
| 1 | (53, 8, 30, 11) | 82 | −1 | 81 |
| 2 | (70, 54, 7, 72) | 37 | +1 | 38 |
| 3 | (15, 28, 80, 80) | 50 | −1 | 49 |
| 4 | (74, 7, 73, 74) | 58 | 0 | 58 |
| 5 | (50, 6, 28, 5) | 2 | +1 | 3 |
| 6 | (71, 17, 37, 53) | 74 | −1 | 73 |
| 7 | (18, 69, 15, 73) | 31 | +1 | 32 |

Alice publishes the a and b columns. The secret and the errors stay with her (the errors are shown here only for teaching).

**Bob encrypts one bit.** Bob sends the letter "A", which is 01000001 in binary, one bit at a time. For the first bit, a 0, he picks a random set of Alice's rows, here rows 0, 2, 5 and 7, and adds them up. The a's add up to u = (68, 36, 61, 11) and the b's to v = 89 + 38 + 3 + 32 = 162, which is 65 mod 97. If the bit were 1, he would also add 48, which is half of 97. He sends u and v.

**Alice decrypts it.** Alice computes v − u · s. Because each b was a · s plus an error, the a · s parts cancel out and only the errors are left, plus 48 if the bit was 1. Here u · s = 68×41 + 36×19 + 61×50 + 11×83 = 7,435, which is 63 mod 97, so v − u · s = 65 − 63 = **2**. That is exactly the sum of the four errors Bob picked up (−1 + 1 + 1 + 1). It is close to 0, not close to 48, so the bit was **0**. For the second bit, a 1, the program shows a leftover of 45, which is 48 plus errors of −3: close to 48, so the bit was **1**. All eight bits come back correctly, and Alice reads "A".

The scheme works because the errors are small: as long as they add up to less than a quarter of 97 either way, Alice can always tell "near 0" from "near 48".

**Eve tries to recover the secret.** Eve has the public key: eight equations, a · s = b, with four unknowns. If the equations were exact, ordinary school algebra (Gaussian elimination) would solve them instantly. Eve tries it anyway and gets s = (96, 55, 3, 61), which is **wrong**. When the program removes the errors and solves again, it gets (41, 19, 50, 83), which is **right**. The small errors are the whole defence: they turn an easy algebra problem into a search for the secret that fits every equation *almost*, and no fast method is known for that search. [Confirmed: run the program, or check with any algebra tool.]

### From the toy to the real thing

The toy has 4 secret numbers mod 97, so Eve could simply try all 97^4 ≈ 88.5 million possibilities. ML-KEM-768 uses the same idea at a size where that is impossible: its secret is 768 numbers (three blocks of 256) in arithmetic mod 3,329, with small errors between −2 and +2 ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), parameter set ML-KEM-768). [Confirmed] The blocks let it work with whole polynomials at once, which keeps it fast; this structured version is called *module* learning with errors. You can run the real standard in [`mlkem_demo.py`](code/learn/mlkem_demo.py), and the real signature standard in [`mldsa_demo.py`](code/learn/mldsa_demo.py).

### Why there is no pattern for a quantum computer to find

Shor's algorithm works on hidden subgroup problems in *commutative* groups (section 2). Lattice problems have been linked to a hidden subgroup problem in a *non-commutative* group, the dihedral group: Oded Regev showed in 2003 that an efficient quantum algorithm for that problem would give an efficient quantum algorithm for a hard lattice problem. No such algorithm is known ([Wikipedia: Hidden subgroup problem](https://en.wikipedia.org/wiki/Hidden_subgroup_problem)). [Confirmed] In plain terms: nobody has found a way to turn the lattice problem into the kind of cycle-finding problem that breaks RSA. As far as we know, the best published quantum attacks on the standardised lattice schemes give only modest speed-ups over ordinary computers, which the parameter choices already allow for. [Our estimate]

## 4. The honest caveat

*Article: "The honest caveat."*

Lattice cryptography is not proven unbreakable, and nothing in cryptography is. Security rests on the fact that very capable people have tried hard for decades to find a fast attack and have not succeeded.

[Anthropic's 30 November papers](https://www.anthropic.com/news/discovering-cryptographic-weaknesses) described new theoretical quantum methods against lattice cryptography. [Confirmed] [Independent reviewers at Trail of Bits](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/) found no practical impact on the standards today. [Reported] Research keeps moving, and that is the reason for hybrid deployment.

**Hybrid** key exchange combines a classical method and a post-quantum one, so that a connection stays secure as long as either holds. On the web this is X25519MLKEM768, standardised in [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt) (August 2026). [Confirmed] The browser sends its ML-KEM-768 public key and its X25519 public key together (1,216 bytes); the server replies with an ML-KEM ciphertext and its own X25519 key (1,120 bytes); and both sides join the two 32-byte secrets, ML-KEM first, into one 64-byte secret that feeds the rest of the handshake (RFC 10024, sections 4.1 to 4.3). [Confirmed] [`hybrid_kem.py`](code/learn/hybrid_kem.py) carries out exactly these steps. If X25519 falls to a quantum computer, the ML-KEM half still protects the session; if a flaw is found in ML-KEM, the X25519 half still does.

For signatures that must be trusted for many years, such as root certificates and firmware, there is also SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)), which is built on hash functions instead of lattices and so does not depend on the same mathematics. [Confirmed]

## 5. What the switch costs

*Article: "What the switch costs."*

The algorithms are free and already built into the major software, so the cost is in size and testing. These are the sizes, in bytes, measured by [`sizes.py`](code/learn/sizes.py) for the post-quantum algorithms (they match FIPS 203 and FIPS 204) and taken from the standards for the classical ones: [Confirmed]

| Algorithm | Used for | Public key | Ciphertext or signature | Quantum-safe? |
|---|---|---|---|---|
| RSA-2048 | keys and signatures | 256 | 256 | No |
| X25519 | key exchange | 32 | 32 | No |
| Ed25519 | signatures | 32 | 64 | No |
| ML-KEM-768 | key exchange | 1,184 | 1,088 | Yes |
| ML-DSA-65 | signatures | 1,952 | 3,309 | Yes |

The raw RSA, X25519 and Ed25519 figures come from [RFC 8017](https://www.rfc-editor.org/rfc/rfc8017), [RFC 7748](https://www.rfc-editor.org/rfc/rfc7748) and [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032); real encodings add a few dozen bytes.

**What this means in practice.**

- **Web connections.** Hybrid key exchange adds 2,272 bytes to the handshake compared with X25519 alone, once per connection. For a typical web page that is not noticeable. [Our estimate] The trouble is that the browser's first message (the ClientHello) no longer fits in a single network packet, and some servers, and some middleboxes such as firewalls and load balancers, mishandle a first message that arrives in pieces. [Reported: [tldr.fail](https://tldr.fail/) documents this bug and lists affected products. It notes that the bug is not specific to post-quantum encryption, but that the larger keys make it more common.]
- **Certificates.** A certificate chain signed with ML-DSA-65 carries several kilobytes of extra signatures and keys. That matters for every connection, and more on slow or constrained links. [Our estimate]
- **Hardware.** Hardware security modules, smart cards and small connected devices need firmware or hardware that supports the new algorithms and has room for the larger keys. Check with each vendor. [Our estimate]
- **Tokens and protocols.** Login tokens (JWT), signed documents and anything with a fixed-size field for a key or signature may need format changes. [Our estimate]

Step 5 of the [Migration Playbook](../PLAYBOOK.md#step-5-test-the-larger-keys-before-you-rely-on-them) lists what to test. Part 3 of this guide (Implement) will measure speed with real tools.

## 6. Three things to do this quarter

*Article: "Three things to do this quarter."*

| Article action | What it means for technical teams | Playbook |
|---|---|---|
| **Confirm hybrid protection is switched on everywhere.** | Check that X25519MLKEM768 is negotiated end to end, from the browser through every load balancer and proxy to the server, and that SSH uses its hybrid post-quantum method. Find anything that silently falls back. | [Step 3](../PLAYBOOK.md#step-3-switch-key-exchange-to-hybrid-mode-first) |
| **Start the inventory with your longest-lived secrets.** | List where RSA and elliptic-curve encryption are used, and rank each use by how long its data must stay secret. | [Steps 1 and 2](../PLAYBOOK.md#step-1-take-an-inventory) |
| **Ask vendors for their ML-KEM and ML-DSA plans in writing.** | Add support for the new standards, and the ability to switch algorithms again, to contracts and renewals. | [Step 7](../PLAYBOOK.md#step-7-build-in-crypto-agility-throughout) |

## 7. The new algorithms at a glance

*Reference section: the algorithms this brief mentions, side by side, so that teams can see what each one is for before choosing.*

NIST has published three post-quantum standards and is working on two more. Each replaces a different part of today's RSA and elliptic-curve use.

| Algorithm | Replaces | Built on | Standard | Former name | Status (December 2026) |
|---|---|---|---|---|---|
| **ML-KEM** | RSA and X25519 key exchange | Lattices | [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) | Kyber | Final, August 2024 [Confirmed] |
| **ML-DSA** | RSA and ECDSA/Ed25519 signatures | Lattices | [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) | Dilithium | Final, August 2024 [Confirmed] |
| **SLH-DSA** | Signatures, as a conservative backup | Hash functions | [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | SPHINCS+ | Final, 13 August 2024 [Confirmed] |
| **FN-DSA** | Signatures where size matters | Lattices | FIPS 206 (planned) | Falcon | Not yet final [Confirmed] |
| **HQC** | Key exchange, as a backup to ML-KEM | Error-correcting codes | Not yet published | HQC | Draft expected, final planned for 2027 [Confirmed] |

### ML-KEM: agreeing on keys

**What it does.** Two parties end up with the same 32-byte secret key, which then encrypts their conversation with an ordinary cipher such as AES. This is the job RSA key transport and X25519 do today. Strictly, ML-KEM is a *key encapsulation mechanism*: one side creates the shared secret and "encapsulates" it for the other, rather than both sides contributing equally as in X25519.

**How it works.** Module learning with errors: the toy scheme in section 3, scaled up to blocks of 256-number polynomials in arithmetic mod 3,329. [Confirmed: FIPS 203]

**Sizes, in bytes** (measured by [`sizes.py`](code/learn/sizes.py), matching FIPS 203): [Confirmed]

| Parameter set | Public key | Ciphertext | Shared secret | Security level |
|---|---|---|---|---|
| ML-KEM-512 | 800 | 768 | 32 | NIST category 1 (comparable to AES-128) |
| ML-KEM-768 | 1,184 | 1,088 | 32 | NIST category 3 (comparable to AES-192) |
| ML-KEM-1024 | 1,568 | 1,568 | 32 | NIST category 5 (comparable to AES-256) |

**Where it is used.** In hybrid form (X25519MLKEM768, [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)) by Chrome and other software for HTTPS, and in [OpenSSH's default hybrid key exchange](https://www.openssh.com/pq.html). [Confirmed]

**Which to choose.** ML-KEM-768, in hybrid mode, is the usual default; ML-KEM-1024 for data that needs the highest security margin. [Our estimate, consistent with what browsers deploy]

**Watch out for.** Larger messages than X25519 (section 5), and implementations that leak timing information. Use a well-maintained library, never your own code. [Our estimate]

**Try it:** [`mlkem_demo.py`](code/learn/mlkem_demo.py), [`hybrid_kem.py`](code/learn/hybrid_kem.py).

### ML-DSA: everyday signatures

**What it does.** Signs messages, documents, software and certificates so that anyone with the public key can check who signed them and that nothing changed. This is the job RSA and elliptic-curve signatures (ECDSA, Ed25519) do today.

**How it works.** Also lattice-based: its security rests on module learning with errors and a related lattice problem called module short integer solutions. [Confirmed: FIPS 204]

**Sizes, in bytes** (measured, matching FIPS 204): [Confirmed]

| Parameter set | Public key | Signature | Security level |
|---|---|---|---|
| ML-DSA-44 | 1,312 | 2,420 | NIST category 2 |
| ML-DSA-65 | 1,952 | 3,309 | NIST category 3 |
| ML-DSA-87 | 2,592 | 4,627 | NIST category 5 |

**Where it is used.** Adoption is earlier than for ML-KEM: libraries, code signing and private certificate systems are adding it, while certificates for public websites are still in transition. Part 3 of this guide will cover the current state with working examples. [Our estimate]

**Which to choose.** ML-DSA-65 as the general default. [Our estimate]

**Watch out for.** Signatures about 50 times larger than Ed25519's, which matters for certificate chains, tokens and constrained devices. [Confirmed for the sizes; the impact is our estimate]

**Try it:** [`mldsa_demo.py`](code/learn/mldsa_demo.py).

### SLH-DSA: the conservative backup for signatures

**What it does.** The same job as ML-DSA, but built only on hash functions such as SHA-256, not on lattices. If a weakness were ever found in lattice cryptography, SLH-DSA would be unaffected. [Confirmed: FIPS 205; based on SPHINCS+]

**How it works.** It builds a very large tree of one-time hash-based signatures; a signature is a path through that tree. "Stateless" means the signer does not have to keep track of which one-time keys it has used, unlike older hash-based schemes. [Confirmed: FIPS 205]

**Sizes, in bytes** (measured with SHA-256, matching FIPS 205): [Confirmed]

| Parameter set | Public key | Signature | Notes |
|---|---|---|---|
| SLH-DSA-SHA2-128s | 32 | 7,856 | "s": smaller signatures, slower signing |
| SLH-DSA-SHA2-128f | 32 | 17,088 | "f": faster signing, larger signatures |

There are 12 parameter sets in all: three security levels (128, 192, 256), each in "s" and "f" versions, using either SHA-2 or SHAKE hashing. [Confirmed]

**Where it fits.** Signatures that are made rarely and must be trusted for a long time: device firmware, root certificates, long-term archives. [Our estimate]

**Watch out for.** Signatures from about 8 KB to 17 KB at the lowest security level, and much slower signing than ML-DSA. [Confirmed for the sizes]

**Try it:** [`slhdsa_demo.py`](code/learn/slhdsa_demo.py), which signs a thermostat firmware update and rejects a tampered copy.

### FN-DSA (Falcon): smaller lattice signatures, not yet final

**What it is.** A lattice signature scheme built on a different kind of lattice (NTRU lattices), with much smaller signatures than ML-DSA. In March 2025 NIST said a draft "will be released shortly as FIPS 206" ([NIST](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption)); as of December 2026 NIST's project page still describes Falcon as "selected for ongoing standardization; that process is underway" ([NIST PQC project](https://csrc.nist.gov/projects/post-quantum-cryptography)). [Confirmed]

**Sizes.** In the original Falcon submission, Falcon-512 has an 897-byte public key and a 666-byte signature, and Falcon-1024 has 1,793 and 1,280 bytes ([falcon-sign.info](https://falcon-sign.info/)). The final standard may differ. [Reported]

**Why it matters.** Where every byte counts, such as certificate chains, FN-DSA may become the preferred lattice signature once it is final. It is considered harder to implement safely than ML-DSA, because signing uses floating-point arithmetic. [Our estimate]

### HQC: a backup for key exchange, not yet published

**What it is.** On 11 March 2025 NIST selected HQC "which will serve as a backup for ML-KEM". It is built on error-correcting codes rather than lattices, so a breakthrough against lattices would not affect it. NIST planned a draft standard about a year later and a final standard in 2027, and said that ML-KEM "will remain the recommended choice for general encryption" ([NIST](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption)). HQC needs more computing resources than ML-KEM. [Confirmed]

### Choosing, in one table

| Job | Use today | Keep an eye on |
|---|---|---|
| Encrypting connections (HTTPS, SSH, VPNs) | ML-KEM-768 in hybrid mode with X25519 | HQC as a backup |
| Everyday signatures (code, documents, internal certificates) | ML-DSA-65 | FN-DSA for smaller signatures |
| Long-lived signatures (firmware, root certificates, archives) | SLH-DSA | |

[Our estimate, based on the sources in this section]

## 8. Sources

- NIST: [FIPS 203 (ML-KEM)](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204 (ML-DSA)](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205 (SLH-DSA)](https://csrc.nist.gov/pubs/fips/205/final); [HQC selection, March 2025](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption); [Post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography)
- Falcon: [falcon-sign.info](https://falcon-sign.info/)
- IETF: [RFC 10024, hybrid key agreement for TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024.txt); [RFC 7748, X25519](https://www.rfc-editor.org/rfc/rfc7748); [RFC 8032, Ed25519](https://www.rfc-editor.org/rfc/rfc8032); [RFC 8017, RSA](https://www.rfc-editor.org/rfc/rfc8017)
- Background: [Shor's algorithm](https://en.wikipedia.org/wiki/Shor%27s_algorithm), [Hidden subgroup problem](https://en.wikipedia.org/wiki/Hidden_subgroup_problem), [Learning with errors](https://en.wikipedia.org/wiki/Learning_with_errors), [Lattice-based cryptography](https://en.wikipedia.org/wiki/Lattice-based_cryptography)
- The caveat: [Anthropic, Discovering cryptographic weaknesses](https://www.anthropic.com/news/discovering-cryptographic-weaknesses); [Trail of Bits, On Anthropic's lattice cryptography results](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/)
- Deployment problems: [tldr.fail](https://tldr.fail/)
- Code: [kyber-py](https://github.com/GiacomoPope/kyber-py) and [dilithium-py](https://github.com/GiacomoPope/dilithium-py) by Giacomo Pope; [slh-dsa](https://github.com/colinxu2020/slhdsa) by Colinxu2020
