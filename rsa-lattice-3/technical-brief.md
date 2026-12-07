# Technical Brief 3: Switching on post-quantum cryptography with the tools you already have

*Companion to the LinkedIn article for Post 3 (Executive brief, part 3, December 2026; title and link to be added once it is published).*

This brief is the in-depth version of the article, for security and IT teams. The first [Technical Brief](../TECHNICAL-BRIEF.md) explained the threat to RSA, and [Technical Brief 2](../rsa-lattice-2/technical-brief.md) explained the lattice-based replacements. This one is about **using** them. Every result in it comes from an example in [`code/`](code/README.md) that you can run on your own Linux machine, with the OpenSSL, OpenSSH and nginx packages your distribution already ships.

Claims are labelled as in the earlier briefs: **[Confirmed]** means a primary source confirms it, or we ran it ourselves and say so; **[Reported]** means a credible source reported it; and **[Our estimate]** is our own judgement.

## Contents

1. [Bottom line](#1-bottom-line)
2. [From understanding to using](#2-from-understanding-to-using)
3. [Check your tools first](#3-check-your-tools-first)
4. [Hello world: the three standards with the openssl command](#4-hello-world-the-three-standards-with-the-openssl-command)
5. [Post-quantum HTTPS](#5-post-quantum-https)
6. [Post-quantum SSH](#6-post-quantum-ssh)
7. [Encrypting a file](#7-encrypting-a-file)
8. [Signing a release](#8-signing-a-release)
9. [What can go wrong](#9-what-can-go-wrong)
10. [Three things to do this month](#10-three-things-to-do-this-month)
11. [Sources](#11-sources)

## 1. Bottom line

- Hybrid post-quantum key exchange already works for HTTPS and SSH with the stock tools of current Linux distributions: OpenSSL 3.5 or later and OpenSSH 10.0 or later, as shipped by Ubuntu 26.04 LTS and Debian 13. For an nginx web server it is one line of configuration; for SSH it is already the default.
- Switching on key exchange is the urgent step, because it protects traffic that attackers can record today and decrypt once a large quantum computer exists ("harvest now, decrypt later").
- Signatures are less urgent for most uses, with one exception: keys that must still be trusted in ten or twenty years, such as firmware-signing keys and root certificates.
- Two things are not ready yet. No packaged tool encrypts a file to a post-quantum key in one command, and browsers do not accept post-quantum certificates from public certificate authorities.

## 2. From understanding to using

Post 1 showed how Shor's algorithm breaks RSA, and Post 2 showed why the lattice-based replacements, ML-KEM ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)) and ML-DSA ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)), give it nothing to work on. This brief covers Steps 2 to 4 of the [Migration Playbook](../PLAYBOOK.md): protecting long-lived data, switching key exchange to hybrid mode, and planning signatures.

The Playbook puts key exchange before signatures, and the reason follows from when each attack has to happen.

1. **Key exchange.** An attacker who records an encrypted session today can keep the recording. When a large quantum computer exists, they can recover the session key from the recorded key exchange and decrypt everything. The attack happens later, but the damage is to data sent today. Only a post-quantum key exchange **at the time the data is sent** prevents it.
2. **Signatures.** To misuse a signature, an attacker has to forge one that someone will accept. That needs a quantum computer **at the moment of the forgery**, and the forged signature is useful only while the victim still trusts the public key it is checked against. A signature checked today cannot be forged backwards in time.
3. **The exception.** A public key that will still be trusted when quantum computers arrive, such as a device's built-in firmware key or a root certificate valid for twenty years, is exposed in the same way as recorded traffic. Those keys belong in the first wave too.

[Our estimate, derived from the reasoning above; it matches the order in the Playbook and in Brief 2.]

## 3. Check your tools first

Two releases brought the new standards into the everyday Linux toolset.

- **OpenSSL 3.5** (April 2025, a long-term-support release) added ML-KEM, ML-DSA and SLH-DSA, and made the hybrid group `X25519MLKEM768` the first key share it offers in TLS by default. [Confirmed: [OpenSSL 3.5 release notes](https://openssl-library.org/news/openssl-3.5-notes)]
- **OpenSSH 10.0** (April 2025) made the hybrid key exchange `mlkem768x25519-sha256` the default. It had been added in OpenSSH 9.9. [Confirmed: [OpenSSH 10.0 release notes](https://www.openssh.com/txt/release-10.0)]

We installed the packages on clean systems and recorded what each distribution ships: [Confirmed: our test, 7 December 2026]

| Distribution | OpenSSL | OpenSSH | Post-quantum ready |
|---|---|---|---|
| Ubuntu 26.04 LTS | 3.5.5 | 10.2p1 | yes, tested end to end |
| Debian 13 "trixie" | 3.5.10 | 10.0p2 | yes, tested end to end |
| Ubuntu 25.10 | 3.5.3 | 10.0p2 | should be (same major versions; not run end to end) |
| Ubuntu 24.04 LTS | 3.0.13 | 9.6p1 | no |
| Ubuntu 22.04 LTS | 3.0.2 | 8.9p1 | no |

[`check-tools.sh`](code/check-tools.sh) does not trust the version number alone. It asks each tool what it can actually do: `openssl list -kem-algorithms` must include ML-KEM-768, `openssl list -signature-algorithms` must include ML-DSA-65 and SLH-DSA-SHA2-128s, `openssl list -tls-groups` must include X25519MLKEM768, and `ssh -Q kex` must include `mlkem768x25519-sha256`. For nginx it checks which OpenSSL the program was **built** with (`nginx -V`), because an nginx built against an older OpenSSL cannot offer the new group even if a newer OpenSSL is installed beside it. On a machine that is too old, every example stops at this check with the same message, rather than failing halfway.

*Try it:* [`code/README.md`, What you need](code/README.md#what-you-need).

## 4. Hello world: the three standards with the openssl command

The three scripts in [`code/hello-world/`](code/hello-world/README.md) repeat the Post 2 teaching demos with the production tool. Each one prints the commands it runs, so a reader can type them by hand.

- **ML-KEM-768 (agreeing on a key).** Alice makes a key pair. Bob runs `openssl pkeyutl -encap` on her public key and gets two things: a 32-byte secret and a 1,088-byte ciphertext. He sends Alice the ciphertext. She runs `openssl pkeyutl -decap` with her private key and gets the same 32-byte secret, which the script checks byte for byte.
- **ML-DSA-65 (everyday signatures).** Alice signs "Pay Bob $100". The signature verifies on that message and fails on "Pay Bob $900".
- **SLH-DSA (the hash-based backup).** A device maker signs a firmware update. The genuine update is accepted and a tampered one is rejected.

The sizes OpenSSL produces match the standards. The public keys are slightly larger on disk because OpenSSL stores them in the standard "SubjectPublicKeyInfo" wrapper, a short header that names the algorithm: 22 bytes for ML-KEM and ML-DSA keys, and 18 bytes for the much shorter SLH-DSA key. [Confirmed: our test, against FIPS 203, 204 and 205]

| Algorithm | Public key in the standard | Public key file from OpenSSL | Ciphertext or signature |
|---|---|---|---|
| ML-KEM-768 | 1,184 | 1,206 (= 1,184 + 22) | 1,088 |
| ML-DSA-65 | 1,952 | 1,974 (= 1,952 + 22) | 3,309 |
| SLH-DSA-SHA2-128s | 32 | 50 (= 32 + 18) | 7,856 |
| SLH-DSA-SHA2-128f | 32 | 50 (= 32 + 18) | 17,088 |

The two SLH-DSA variants trade size for speed. On our test machine the "s" (small) variant took about 318 milliseconds to sign and the "f" (fast) variant about 22 milliseconds, roughly fifteen times faster, for a signature more than twice as large. Timings depend on the machine. [Confirmed: our test]

As a cross-check, we fed OpenSSL's output into the pure-Python libraries used in Post 2. An ML-DSA signature made by OpenSSL verifies in `dilithium-py` (which also rejects the $900 message), and OpenSSL decapsulates an ML-KEM ciphertext made by `kyber-py` to the same secret. Two independent implementations agreeing is good evidence that both follow the standard. [Confirmed: our test]

*Try it:* [`code/hello-world/`](code/hello-world/README.md).

## 5. Post-quantum HTTPS

### What "hybrid" means on the wire

In TLS 1.3 the browser opens with a ClientHello that already contains a "key share" for the key exchange it hopes the server will pick. The hybrid group `X25519MLKEM768` is defined in [RFC 10024](https://www.rfc-editor.org/info/rfc10024/) (August 2026). [Confirmed] Its key shares are simply both algorithms side by side:

1. **The browser sends** an ML-KEM-768 public key (1,184 bytes) followed by an X25519 public key (32 bytes): 1,216 bytes, against 32 for X25519 alone.
2. **The server replies** with an ML-KEM-768 ciphertext (1,088 bytes) followed by its own X25519 public key (32 bytes): 1,120 bytes, against 32.
3. **Both sides compute** the ML-KEM shared secret and the X25519 shared secret, and feed the two joined together into the TLS key schedule. [Confirmed: RFC 10024]

The extra cost is therefore 1,184 bytes from the browser and 1,088 bytes from the server: 2,272 bytes once per connection, the figure given in Brief 2. Because both secrets go into the session key, an attacker has to break X25519 **and** ML-KEM to read the traffic. A quantum computer breaks X25519, and a hypothetical flaw in the new lattice mathematics could break ML-KEM, but not both at once. That is why the first deployments are hybrid.

### The three steps in `https/run.sh`

1. **A strict test server.** `openssl s_server` on port 8443 accepts only `X25519MLKEM768`. A current client connects and reports the hybrid group. A client that offers only classical X25519 is refused, because the two sides have no group in common.
2. **nginx switched on.** A private, unprivileged nginx on port 9443 has this one line in its server block:

   ```nginx
   ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
   ```

   The list is in order of preference: the hybrid group first, then classical groups so that older clients can still connect. `curl` fetches a page and reports `TLSv1.3 / TLS_AES_256_GCM_SHA384 / X25519MLKEM768`, and an old client is still served with classical X25519. That second result is the point of the fallback: switching on post-quantum key exchange does not lock anyone out. [Confirmed: our test]
3. **Public websites.** [`check-site.sh`](code/https/check-site.sh) connects the way a current browser does, offering the hybrid group first, and reports what the server chose.

### How to tell what you got

OpenSSL's test client prints the result in one line. A post-quantum connection shows `Negotiated TLS1.3 group: X25519MLKEM768`; a classical one shows only a `Temp Key` line such as `X25519, 253 bits`. `check-site.sh` reads these lines and exits with 0 if every site is post-quantum, 1 if any is not and 2 if it could not connect, so it can run in a monitoring job. In a browser, the security section of the developer tools names the key exchange.

On 7 December 2026: [Confirmed: our test; these results change as sites upgrade]

| Site | Key exchange |
|---|---|
| www.google.com | X25519MLKEM768 (post-quantum) |
| www.cloudflare.com | X25519MLKEM768 (post-quantum) |
| github.com | X25519 (classical only) |

### What does not change

The server's certificate in these examples is an ordinary elliptic-curve one. Post-quantum key exchange protects the session keys; it does not change how the server proves its identity. That is the right order of work, for the reason in [section 2](#2-from-understanding-to-using): a certificate only has to resist forgery while it is valid, and public post-quantum certificates are not available yet ([section 8](#8-signing-a-release)).

*Try it:* [`code/https/`](code/https/README.md).

## 6. Post-quantum SSH

For SSH, the work is mostly checking, not configuring. OpenSSH 10.0 and later choose `mlkem768x25519-sha256` whenever both ends support it. It is built the same way as the TLS hybrid: ML-KEM-768 and X25519 side by side, with both secrets feeding the session key. [Confirmed: [OpenSSH 10.0 release notes](https://www.openssh.com/txt/release-10.0)] Since OpenSSH 10.1, the client also warns when a connection is **not** using a post-quantum key exchange. [Confirmed: [OpenSSH 10.1 release notes](https://www.openssh.com/txt/release-10.1)]

[`ssh/run.sh`](code/ssh/run.sh) proves it in three steps.

1. **A private server.** It starts its own `sshd` as an ordinary user on port 2222, with its own keys and a configuration that allows only `KexAlgorithms mlkem768x25519-sha256`. It does not touch the system's SSH service.
2. **Proof.** With `ssh -v`, the client prints the negotiated method on a `kex: algorithm:` line, which shows `mlkem768x25519-sha256`. A client that offers only the classical `curve25519-sha256` is refused with "no matching key exchange method found". [Confirmed: our test]
3. **A public server.** [`check-server.sh`](code/ssh/check-server.sh) starts a connection, reads the key exchange and stops before logging in, so it needs no account. On 7 December 2026, `github.com` used `mlkem768x25519-sha256`. [Confirmed: our test]

GitHub's SSH service was post-quantum on the same day its website was not. One organisation can be at different stages on different services, which is why [Step 1 of the Playbook](../PLAYBOOK.md#step-1-take-an-inventory) lists each service separately.

For a real server, [`sshd-pq.conf`](code/ssh/sshd-pq.conf) is a drop-in file for `/etc/ssh/sshd_config.d/` in two stages:

- **Stage 1** lists the hybrid methods first (`mlkem768x25519-sha256`, then the older hybrid `sntrup761x25519-sha512` under both of its names) and keeps classical `curve25519-sha256` last, so older clients can still connect.
- **Stage 2**, once every client is new enough, removes the classical method. Older clients are then refused, as in step 2 above.

Check the file with `sudo sshd -t`, and keep a session open while you test a new one, so that a mistake cannot lock you out.

*Try it:* [`code/ssh/`](code/ssh/README.md).

## 7. Encrypting a file

### Why there is no one-command answer yet

Files kept for years, such as contracts, health records and board papers, are exactly the data that "harvest now, decrypt later" threatens. Yet as of December 2026 no tool packaged by the major Linux distributions encrypts a file to an ML-KEM key in one command. OpenSSL 3.5's `cms` command refuses an ML-KEM recipient ("operation not supported for this keytype"), and the packaged `age` (version 1.2.1) has no post-quantum mode. [Confirmed: our test, Ubuntu 26.04 and Debian 13]

### The recipe

So [`pq-encrypt.sh`](code/encrypt-a-file/pq-encrypt.sh) and [`pq-decrypt.sh`](code/encrypt-a-file/pq-decrypt.sh) build the method from standard OpenSSL commands. Bob encrypts a file for Alice in five steps.

1. **Encapsulate.** `openssl pkeyutl -encap` on Alice's ML-KEM-768 public key gives a fresh 32-byte secret and a 1,088-byte ciphertext. Every file gets a new secret.
2. **Derive two keys.** HKDF-SHA256 (`openssl kdf`) stretches the 32-byte secret into 64 bytes. The first 32 are the encryption key and the last 32 are the authentication key. A fixed label (`rsa-lattice-3 pq-file v1`) is mixed in, so these keys cannot be confused with keys derived for any other purpose.
3. **Encrypt.** AES-256 in counter mode (`openssl enc -aes-256-ctr`) encrypts the file with the encryption key and a random 16-byte starting value (the IV). Counter mode is used because `openssl enc` does not offer the authenticated GCM mode.
4. **Authenticate.** HMAC-SHA256 (`openssl mac`) with the authentication key covers everything before it and the encrypted file, giving a 32-byte tag. This is "encrypt-then-MAC".
5. **Write the file.** The layout is a 4-byte label `PQF1`, the 1,088-byte ML-KEM ciphertext, the 16-byte IV, the 32-byte tag, and then the encrypted file. The fixed header is 4 + 1,088 + 16 + 32 = **1,140 bytes**, so the 75-byte report in the example becomes 1,140 + 75 = 1,215 bytes.

Alice reverses the steps. She decapsulates the ciphertext with her private key to get the same 32-byte secret, derives the same two keys, and recomputes the tag. **Only if the tag matches** does she decrypt. If Eve tries with her own private key, she gets a different secret, so the tag does not match and nothing is decrypted. The same happens if anyone changes a single byte in transit. Beyond the example, the tools were tested with files from 0 bytes to 50 MB and with 213 single-byte changes spread over every part of the file; every change was rejected. [Confirmed: our test]

This is a sound, standard construction, but it is a **teaching recipe**, not a standard file format: no other tool reads it. Use it to learn the method, and switch to a maintained tool that supports ML-KEM once your distribution ships one. [Our estimate]

*Try it:* [`code/encrypt-a-file/`](code/encrypt-a-file/README.md).

## 8. Signing a release

[`sign-a-release/run.sh`](code/sign-a-release/run.sh) follows a software maker who signs a release, `thermo-app-2.1.tar.gz`, with an ML-DSA-65 key, producing a 3,309-byte signature. Users check the signature with the maker's public key before installing. Then an attacker tries twice. [Confirmed: our test]

- **Attack A: change the file, keep the signature.** Malware is added to the install script and the original signature is left in place. Verification fails, because the signature covers every byte of the original file.
- **Attack B: change the file and sign it again.** The attacker signs the changed file with their own ML-DSA key. The signature is mathematically valid, but verification against the **maker's** public key still fails.

Attack B shows where the real trust lies: in the public key, not in the signature. A user who downloads the attacker's public key alongside the attacker's file would be fooled. The maker's public key therefore has to reach users by a separate, trusted route: the maker's website over HTTPS, the documentation, or built into the previous version of the software. The private key belongs on the build machine, ideally in a hardware security module.

For signatures that must stay trusted for decades, such as device firmware or a root certificate, SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)) is the conservative choice. It relies only on hash functions, not on lattices, so it would survive even a breakthrough against lattice problems. The same scripts work with an SLH-DSA key, at the cost of 7,856-byte signatures instead of 3,309 (section 4).

### What is not ready: post-quantum certificates on the public web

Browsers do not yet accept certificates signed with ML-DSA from public certificate authorities. Google has said that Chrome has "no immediate plan" to add traditional X.509 certificates containing post-quantum cryptography to the Chrome Root Store. Instead it is working on Merkle Tree Certificates, a smaller format being developed at the IETF, with a separate quantum-resistant root program planned in phases through 2027. [Confirmed: [Google Security Blog, 27 February 2026](https://security.googleblog.com/2026/02/cultivating-robust-and-efficient.html)] For now, ML-DSA certificates are for private systems, such as internal services and test environments, where you control both ends. [Our estimate]

*Try it:* [`code/sign-a-release/`](code/sign-a-release/README.md).

## 9. What can go wrong

- **Larger handshakes.** With the hybrid key share, the browser's opening message no longer fits in one network packet. Some servers, firewalls and load balancers mishandle an opening message that arrives in pieces, and the connection fails or stalls. [Reported: [tldr.fail](https://tldr.fail/) documents the bug and lists affected products.] Test through the whole path, including load balancers, proxies and content delivery networks, and not only against the server itself.
- **A silent fall back to classical.** Because the configuration keeps classical groups as a fallback (which is what keeps older clients working), a connection that should be post-quantum can quietly end up classical: a proxy in the middle that does not support the new group, or an old library on one side. Nothing fails, so nobody notices. `check-site.sh` and `check-server.sh` exist to catch this, and both exit with a non-zero code so that a monitoring job can raise an alert. On the SSH side, OpenSSH 10.1's warning does the same for interactive users (section 6).
- **Mixed fleets.** A server's tools come from its own distribution, and section 3 shows that Ubuntu 24.04 LTS, which is still widely deployed, ships OpenSSL 3.0 and OpenSSH 9.6. Containers built on older base images carry their own older OpenSSL, and many language runtimes bundle their own TLS code with their own versions and defaults. Each needs checking on its own. [Our estimate]
- **The TLS connection ends somewhere else.** If a load balancer or content delivery network sits in front of your site, that is where the browser's TLS connection ends. Switching on nginx behind it changes nothing for visitors; switch it on at the edge. [Our estimate]

## 10. Three things to do this month

| Action | How | Playbook |
|---|---|---|
| **Check your own endpoints.** | Run `check-site.sh` on your websites and APIs and `check-server.sh` on your SSH servers, including the services you depend on. Put both in monitoring. | [Step 3](../PLAYBOOK.md#step-3-switch-key-exchange-to-hybrid-mode-first) |
| **Switch on one service.** | On a server running Ubuntu 26.04 or Debian 13, add the `ssl_ecdh_curve` line to one nginx site, or at your load balancer, and watch the error rates for a week before rolling it out further. | [Steps 3 and 5](../PLAYBOOK.md#step-5-test-the-larger-keys-before-you-rely-on-them) |
| **List your long-lived signing keys.** | Firmware keys, code-signing keys and root certificates that must still be trusted in ten years are the signatures to move first. This list feeds the inventory in Post 4. | [Step 4](../PLAYBOOK.md#step-4-plan-signatures-and-certificates-next) |

## 11. Sources

- NIST: [FIPS 203 (ML-KEM)](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204 (ML-DSA)](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205 (SLH-DSA)](https://csrc.nist.gov/pubs/fips/205/final)
- IETF: [RFC 10024, post-quantum hybrid key agreement for TLS 1.3](https://www.rfc-editor.org/info/rfc10024/)
- OpenSSL: [OpenSSL 3.5 release notes](https://openssl-library.org/news/openssl-3.5-notes)
- OpenSSH: [release notes 10.0](https://www.openssh.com/txt/release-10.0), [release notes 10.1](https://www.openssh.com/txt/release-10.1), [OpenSSH and post-quantum cryptography](https://www.openssh.com/pq.html)
- Google: [Cultivating a robust and efficient quantum-safe HTTPS (Google Security Blog, 27 February 2026)](https://security.googleblog.com/2026/02/cultivating-robust-and-efficient.html)
- nginx: [`ssl_ecdh_curve`](https://nginx.org/en/docs/http/ngx_http_ssl_module.html#ssl_ecdh_curve)
- Deployment problems: [tldr.fail](https://tldr.fail/)
- Our tests: every [Confirmed: our test] result comes from [`code/tests/run-all.sh`](code/tests/run-all.sh) and the example scripts, run on Ubuntu 26.04.1 LTS and Debian 13 on 7 December 2026.
- Code used for the cross-check: [kyber-py](https://github.com/GiacomoPope/kyber-py) and [dilithium-py](https://github.com/GiacomoPope/dilithium-py) by Giacomo Pope
