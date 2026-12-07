# Replacing RSA with Lattice Cryptography: Explained Simply

This note collects plain-language explanations of RSA, the two jobs it does on our servers, why it can't be removed yet, the new lattice standards, and the steps for switching.

**Contents**

1. [What RSA does](#1-what-rsa-does)
2. [RSA's two jobs on a server](#2-rsas-two-jobs-on-a-server)
3. [How to replace RSA with lattice cryptography on our servers](#3-how-to-replace-rsa-with-lattice-cryptography-on-our-servers)
4. [Why we can't remove RSA fully yet](#4-why-we-cant-remove-rsa-fully-yet)
5. [The new methods: ML-KEM, ML-DSA, SLH-DSA and others](#5-the-new-methods-ml-kem-ml-dsa-slh-dsa-and-others)
6. [Briefing page for management](#6-briefing-page-for-management)

---

## 1. What RSA does

RSA is a way of **keeping messages secret on the internet**, even when strangers can see everything we send.

### The problem it solves

When someone opens a website, their data (passwords, bank details, messages) travels through many computers nobody controls: Wi-Fi routers, internet providers, other networks. **Anyone along the way could read it.**

So the data has to be **locked** (encrypted) before it's sent. That raises a question: **how do two computers that have never met agree on a key, when everyone is watching?** If the server just sent the key, an eavesdropper would copy it.

RSA solves this.

### How RSA works: the padlock idea

Imagine our server has:

- **Open padlocks** that it gives to anyone who asks. This is the **public key**.
- **One key** that opens those padlocks, which it **never shares**. This is the **private key**.

Then:

1. A user visits our server and gets one of its open padlocks.
2. The user puts a message in a box and **snaps the padlock shut**.
3. The box travels over the internet. An attacker can see it but **can't open it**.
4. Our server opens it with its private key.

**Anyone can lock, but only our server can unlock.**

### Why it's safe today, and why quantum is a problem

The private key is made from **two huge secret numbers multiplied together**. The public key contains the result.

- Multiplying two numbers is easy.
- Splitting the result back into the two numbers is practically impossible for normal computers when the numbers are hundreds of digits long.

**A quantum computer running Shor's algorithm could do that splitting quickly.** The demo in `rsa-lattice-1/code/demo.py` shows it on small numbers (3233 = 61 × 53). Once someone can split the number, they can rebuild the private key and open every box.

---

## 2. RSA's two jobs on a server

| | Job | Everyday comparison | Switch to lattice today? |
|---|---|---|---|
| **Job 1** | Securely agree on a **secret key** | Passing a house key to a friend without anyone copying it | **Yes, do it now** |
| **Job 2** | **Prove** the server is who it says it is | Showing your ID card | **Not yet.** The world isn't ready. |

### Job 1: agree on a secret key

**Why we need a secret key at all.** The padlock method is **slow**. It's fine for a tiny message but too slow for a whole website, video or file. So computers use a trick:

1. They use the slow padlock method **once**, at the start, to safely share a **small secret key**.
2. After that, they lock all the real data with that key using a **fast** method (AES).

**Example:**

1. A customer opens `yourbank.com`.
2. The browser and the bank's server **agree on a secret key**, for example `7F3A...` (Job 1).
3. Everything after that (login, balance, transfers) is locked with `7F3A...`.
4. When the page closes, the key is thrown away. The next visit gets a new one.

(Strictly speaking, most servers today do Job 1 with a cousin of RSA called elliptic-curve cryptography, or ECC. It has the same quantum weakness, so the fix is the same.)

**Why Job 1 is urgent: "harvest now, decrypt later."** An attacker can do this **today**:

1. **Record** all the locked traffic between users and our server, and store it.
2. **Wait** until a quantum computer exists.
3. Use it to work out the secret key from the recording.
4. **Unlock everything** they stored.

Data sent today, such as medical records, bank data or business secrets, could be read in 2035.

**The fix:** replace the RSA/ECC method in Job 1 with a **lattice method (ML-KEM)**, which quantum computers can't break. Then even if attackers record traffic today, they can't unlock it later. Usually this is just a **software update plus one setting** on the server.

### Job 2: prove identity

Our **certificate** is a digital ID card signed by a trusted authority. It proves to the browser that it's talking to our real server, not an impostor.

**Why Job 2 can wait:** a fake ID only matters at the moment someone checks it. A quantum computer in 2035 can't go back and fake an ID check that happened in 2026.

---

## 3. How to replace RSA with lattice cryptography on our servers

### Step 1: Make a list

Write down every server and what it runs:

- Website or API (Nginx, Apache, etc.)
- SSH (how we log in to servers)
- VPN
- Load balancer or cloud (AWS, Cloudflare, Azure)
- Databases and other internal services

### Step 2: Update the software

Lattice support comes from two programs that are already on our servers:

- **OpenSSL** needs version **3.5 or newer** (for websites and APIs)
- **OpenSSH** needs version **10.0 or newer** (for SSH logins)

Check them with:

```bash
openssl version
ssh -V
```

If they're older, upgrade the operating system or the package, or put a lattice-capable proxy in front of the old server.

### Step 3: Turn on lattice for the website (Job 1)

Add one setting to the web server. It means "use lattice (ML-KEM) plus the classic method together, and fall back to classic for old browsers." This needs **TLS 1.3**.

**Nginx:**

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
```

**Apache:**

```apache
SSLProtocol -all +TLSv1.2 +TLSv1.3
SSLOpenSSLConfCmd Groups X25519MLKEM768:X25519:prime256v1
```

**HAProxy:**

```
ssl-default-bind-curves X25519MLKEM768:X25519:P-256
```

The existing certificate stays as it is.

### Step 4: Turn on lattice for SSH (Job 1)

With OpenSSH 10 or newer it's **already on by default**. To make sure, set this in `/etc/ssh/sshd_config`:

```
KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512,curve25519-sha256
```

Check what a server supports and uses:

```bash
ssh -Q kex | grep -E 'mlkem|sntrup'
ssh -v user@server 2>&1 | grep 'kex: algorithm'
```

SSH host and user keys stay Ed25519 or RSA for now. Remove any RSA-1024 keys and `ssh-rsa` (SHA-1) signatures now; they're weak even against ordinary computers.

### Step 5: Check the load balancer, CDN or cloud

If traffic passes through a load balancer or CDN (AWS, Cloudflare, Azure, F5, etc.) before reaching our server, that's where the secure connection is made. Turn on its **post-quantum TLS** setting in its control panel. Otherwise our server settings won't reach visitors.

Also check reverse proxies, API gateways and service meshes (Envoy, Istio, Traefik), and test through firewalls and middleboxes. The larger lattice messages can break older equipment.

### Step 6: Test it

```bash
openssl s_client -connect yourserver.com:443 -groups X25519MLKEM768 </dev/null 2>&1 | grep -i group
# expect: Negotiated TLS1.3 group: X25519MLKEM768
```

### Step 7 (later): Replace the certificates (Job 2)

When certificate providers start issuing lattice certificates (**ML-DSA**), swap the certificates. Only then is RSA fully gone.

### Step 8 (last): Remove RSA completely

When nothing on the list from Step 1 still needs RSA, switch it off. NIST's deadline is 2035.

### Other places RSA is used

| Area | What to do |
|---|---|
| **VPN** | IPsec: strongSwan 6+ supports ML-KEM. WireGuard: add a pre-shared key (`PresharedKey`) as an interim post-quantum layer. |
| **Internal PKI / mTLS** | With OpenSSL 3.5, ML-DSA certificates can be issued for internal services. Pilot first, since every client must support it. |
| **Public certificates** | Keep RSA/ECDSA until browsers and public CAs support ML-DSA. |
| **Data at rest** | AES-256 is fine. Find data keys wrapped with RSA (KMS, backups, database encryption) and plan to re-wrap them. |
| **JWT / SAML / OIDC tokens** | Signed with RS256/ES256. Wait for library and identity-provider support for ML-DSA, and make the algorithm configurable now. |
| **Code and firmware signing** | Long-lived, so plan for ML-DSA or SLH-DSA. |
| **HSMs / smart cards** | Ask vendors for firmware with ML-KEM and ML-DSA. This often has the longest lead time. |
| **Databases, mail, LDAP, message queues** | Same as websites: upgrade the library, enable TLS 1.3, add the hybrid group. |

### Summary

| What | Today | Later |
|---|---|---|
| Update OpenSSL and OpenSSH | Do now | |
| Turn on lattice key exchange (website, SSH, load balancer) | Do now | |
| Keep the RSA certificate | Keep it | |
| Replace the certificate with a lattice one | | When available |
| Remove RSA completely | | At the end (by 2035) |

The real-tool examples in [`code/`](code/) (`https/`, `ssh/`, `check-tools.sh`) put these steps into practice.

---

## 4. Why we can't remove RSA fully yet

- **Job 1 can switch to lattice today.** It's a software update and one setting on the server. Old browsers that don't understand lattice fall back to the old method instead of failing.
- **Job 2 can't switch yet.** The ID card (certificate) has to be issued by a company browsers trust (a certificate authority), and browsers have to accept it. Today, neither public certificate authorities nor browsers support lattice ID cards for websites. **If we replaced our RSA certificate today, customers' browsers would refuse to open our website.**

Other reasons:

- **Old equipment and partners:** old phones, partner systems, load balancers, VPN boxes and hardware key stores (HSMs) may only understand RSA/ECC. Hybrid lets them fall back instead of breaking.
- **SSH:** logins already use lattice for Job 1, but SSH keys have no standard lattice version yet.
- **Safety net:** lattice cryptography is new. Running it alongside the proven classic method keeps us safe as long as either one holds.
- **Job 2 isn't under attack from recordings:** a certificate can't be broken later from a recording, so keeping it a while longer costs little risk.
- **There is a clear end date:** NIST plans to deprecate RSA and ECC after 2030 and disallow them after 2035 ([NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/ipd)).

---

## 5. The new methods: ML-KEM, ML-DSA, SLH-DSA and others

The new quantum-safe methods are replacement tools for RSA's two jobs:

| Job | Old tool (quantum-vulnerable) | New tool |
|---|---|---|
| **Job 1: agree on a secret key** | RSA, ECC (X25519) | **ML-KEM** |
| **Job 2: prove identity (signatures)** | RSA, ECC (ECDSA, Ed25519) | **ML-DSA** or **SLH-DSA** |

NIST published these three as official standards in August 2024.

### ML-KEM: makes the secret key (Job 1)

- **Full name:** Module-Lattice Key Encapsulation Mechanism. Standard: **[FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)**. Original name: **Kyber**.
- **What it does:** lets a browser and a server agree on a secret key.
- **Built on:** lattice maths. It hides a secret inside equations with small random errors added (see `rsa-lattice-2/code/learn/lwe_by_hand.py`). Shor's algorithm can't solve this.
- **Sizes:** ML-KEM-512, **ML-KEM-768** (the usual choice) and ML-KEM-1024.
- **Where it's used today:** Chrome, Firefox, Cloudflare, OpenSSL 3.5 and OpenSSH 10, combined with X25519 as "X25519MLKEM768". **This is the one to switch on now.**

### ML-DSA: digital signatures (Job 2)

- **Full name:** Module-Lattice Digital Signature Algorithm. Standard: **[FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)**. Original name: **Dilithium**.
- **What it does:** signs things to prove who made them and that nothing was changed: website certificates, software updates, documents, login tokens.
- **Built on:** lattice maths, like ML-KEM.
- **Sizes:** ML-DSA-44, **ML-DSA-65** (the usual choice) and ML-DSA-87.
- **Where it's used:** the main replacement for RSA and ECDSA signatures, once browsers and certificate authorities support it.

### SLH-DSA: the backup signature method (Job 2)

- **Full name:** Stateless Hash-Based Digital Signature Algorithm. Standard: **[FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)**. Original name: **SPHINCS+**.
- **What it does:** the same job as ML-DSA (signatures).
- **Built on:** **hash functions** (like SHA-256), **not lattices**. Hash functions have been studied for decades and are very well understood.
- **Why it exists:** a safety net. If someone ever finds a weakness in lattice maths, SLH-DSA is unaffected.
- **Downside:** signatures are large (about 8–50 KB) and signing is slow.
- **Where it's used:** things that must be trusted for many years and are hard to update, such as root certificates, device firmware and long-term archives.

### The difference between the three

| | **ML-KEM** | **ML-DSA** | **SLH-DSA** |
|---|---|---|---|
| Job | Job 1: secret key | Job 2: signature | Job 2: signature |
| Replaces | RSA/ECC key exchange | RSA/ECDSA signatures | RSA/ECDSA signatures |
| Maths | Lattice | Lattice | Hash functions |
| Speed | Very fast | Fast | Slow to sign |
| Size (typical) | 1,184-byte key | 3,309-byte signature | 7,856+ byte signature |
| Standard | FIPS 203 | FIPS 204 | FIPS 205 |
| Use on our servers | **Now** (hybrid) | Later (certificates) | Special cases (firmware, root certificates) |

In one line each:

- **ML-KEM** locks the door: a fast lattice method for agreeing on a secret key.
- **ML-DSA** is the ID card: a fast lattice method for signing and proving identity.
- **SLH-DSA** is the spare ID card: slower and bigger, but built on different maths, as a backup.

### Other methods you may hear about

| Name | Job | Maths | Status |
|---|---|---|---|
| **FN-DSA** (from **Falcon**) | Signature | Lattice | NIST standard **FIPS 206**, still a draft at last check. Much smaller signatures than ML-DSA (about 666 bytes) but harder to implement safely. Good where size matters. |
| **HQC** | Secret key | Error-correcting codes | Chosen by NIST in 2025 as a **backup to ML-KEM** that doesn't rely on lattices. Final standard expected around 2027. |
| **Classic McEliece** | Secret key | Error-correcting codes | Very old and trusted, but public keys are huge (about 260 KB to 1 MB). Used in a few niche, high-security systems. |
| **XMSS / LMS** | Signature | Hash functions | Older hash-based signatures. Approved for firmware and code signing, but every signature made must be tracked, which is risky to manage. |
| **X25519MLKEM768** | Secret key | ECC + lattice | Not a new algorithm: today's X25519 and ML-KEM-768 **used together** (hybrid). This is what we turn on in Nginx, Apache and OpenSSH. |

Check NIST's website for the current status of FIPS 206 and HQC before planning around them.

### The cost: lattice keys and signatures are larger

Output of `rsa-lattice-2/code/learn/sizes.py` (all sizes in bytes):

| Algorithm | Used for | Public key | Ciphertext or signature | Quantum-safe? |
|---|---|---|---|---|
| RSA-2048 | keys and signatures | 256 | 256 | No |
| X25519 | key exchange | 32 | 32 | No |
| Ed25519 | signatures | 32 | 64 | No |
| ML-KEM-768 | key exchange | 1,184 | 1,088 | Yes |
| ML-DSA-65 | signatures | 1,952 | 3,309 | Yes |

- **Public key:** the size of the "open padlock" the server hands out.
- **Ciphertext:** for key exchange, the locked box that carries the secret key. It's sent **once per connection**; the actual data after that is locked with AES and doesn't grow.
- **Signature:** for signature methods, the size of the "stamp" on a certificate.

| Old → New | How much bigger |
|---|---|
| X25519 key (32) → ML-KEM key (1,184) | about **37×** |
| Ed25519 signature (64) → ML-DSA signature (3,309) | about **52×** |
| RSA signature (256) → ML-DSA signature (3,309) | about **13×** |

**For one connection this hardly matters:** a few extra KB is tiny next to one photo on a web page. **It matters for the equipment in between:** the first message of a connection no longer fits in one network packet, so some old firewalls, load balancers and proxies drop it. Certificate chains can grow from about 2–3 KB to 15+ KB, and small devices may struggle. **Test the network path before switching.**

### What this means for our servers

| Now | Later | Only if needed |
|---|---|---|
| **ML-KEM** (as X25519MLKEM768) for TLS and SSH | **ML-DSA** certificates, when browsers and CAs support them | **SLH-DSA** for firmware or root certificates, **FN-DSA** where signatures must be small |

---

## 6. Briefing page for management

An interactive briefing page explains all of this for a non-technical audience:

**https://claude.ai/artifact/4cf8uHMJ6C1zgw8vfFWgTC** (private until shared from that page)

Its source is [`lattice-explainer.html`](lattice-explainer.html) in this folder.

What's on it:

1. **The ask** in one sentence: switch key exchange to lattice now, and keep RSA certificates until the industry is ready.
2. **An animation with a real example.** Press **Play** to watch:
   - Job 1: the browser and server swap key shares and both get the same secret key.
   - Job 2: the server sends its certificate and the browser checks it.
   - The customer's message is sent locked while an attacker records everything.
   - The year jumps to **2035** and a quantum computer attacks the recording.
   - With **"Today: RSA / ECC only"** the message is revealed. With **"Upgraded: + lattice"** it stays locked.

   Any message can be typed in. It's really encrypted with AES-256 in the browser, so the ciphertext shown is genuine.
3. **What RSA does:** the padlock and private key.
4. **Job 1 and Job 2 side by side:** an everyday comparison, quantum risk, replacement and effort for each.
5. **Why we can't switch RSA off yet:** the six reasons from section 4.
6. **The cost:** a bar chart of key and signature sizes.
7. **A 3-stage plan:** Now, Next, and By 2030–35.

**For the meeting:** run it once in "Today" mode so the message gets stolen, then switch to "Upgraded" and run it again so it stays locked. That comparison is the main point.

---

*Sources: [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final), [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/ipd), [OpenSSH post-quantum notes](https://www.openssh.com/pq.html).*
