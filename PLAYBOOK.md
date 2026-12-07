# The Migration Playbook: from RSA to lattice cryptography in seven steps

This playbook explains how to move an organisation's systems from RSA and elliptic-curve encryption to the post-quantum standards, in the order we recommend. It is written for the engineers and technical leads who will plan the work. The [Technical Brief](TECHNICAL-BRIEF.md) explains why the work is needed now, and the demos in [`learn/`](rsa-lattice-2/code/learn/) show what the new algorithms do.

Claims are labelled the same way as in the Technical Brief: **[Confirmed]** means a primary source confirms it, **[Reported]** means a credible outlet reported it, and **[Our estimate]** is our own judgement.

## The short version

Find every place your systems use RSA and elliptic-curve encryption. Protect long-lived data first. Switch key exchange to hybrid post-quantum mode now, because that is what stops "harvest now, decrypt later". Move signatures and certificates next, because they take longer to change but are less urgent. Test the larger keys before you rely on them, retire RSA last, and make sure the next change of algorithm is a configuration change rather than a rewrite.

## Step 1. Take an inventory

You cannot replace what you cannot find, and RSA and elliptic-curve encryption are usually in many more places than anyone expects. The obvious places are website certificates and the servers that use them, but the inventory also needs to cover SSH keys, VPNs, software and firmware signing, login and API tokens (JWT, SAML and OpenID Connect), hardware security modules, smart cards, databases that encrypt data at rest, and the products your vendors and partners connect to your systems.

For each item, record which algorithm and key size it uses, which system and team own it, what data it protects, and how long that data must stay secret. A spreadsheet is enough to start with. Part 3 of this guide will add a scanner and a template.

## Step 2. Prioritise by how long the data must stay secret

The order of work should follow a simple test known as Mosca's theorem, proposed by Michele Mosca of the Institute for Quantum Computing at the University of Waterloo in his 2018 paper "Cybersecurity in an Era with Quantum Computers: Will We Be Ready?" ([IEEE Security & Privacy](https://doi.org/10.1109/MSP.2018.3761723); [summary](https://en.wikipedia.org/wiki/Michele_Mosca)). [Reported] Let **x** be the number of years the data must stay secret, **y** the number of years the migration will take, and **z** the number of years until a quantum computer can break today's encryption. If x + y is greater than z, data you are sending today will still be sensitive when it can be read, and you are already late.

Nobody knows z, so it is safer to plan with a range than with a single date. [Our estimate] A 2035 planning horizon, which is the year NIST has set for disallowing RSA and elliptic-curve encryption ([NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/ipd)), is a reasonable outer limit; the Technical Brief explains why the real date could be earlier.

In practice this puts health records, financial records, legal and government data, trade secrets and long-term identity data at the front of the queue, and short-lived data, such as a one-time session for reading public web pages, at the back.

## Step 3. Switch key exchange to hybrid mode first

Key exchange is how two systems agree on the secret key that protects a conversation. It is the part an attacker can attack later from a recording, which is why it comes first.

The recommended way to switch is **hybrid** key exchange, which runs a classical method and a post-quantum method together and combines their results, so that the connection stays secure as long as either one holds. For web traffic this is the X25519MLKEM768 method, standardised in [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt) [Confirmed]. Chrome and OpenSSL already use it by default, as the Technical Brief documents, and [recent OpenSSH versions use a hybrid post-quantum method by default](https://www.openssh.com/pq.html) [Confirmed]. Much of this step is therefore about checking rather than building: confirm that the hybrid method is actually negotiated end to end, and find the load balancers, proxies, firewalls and old clients that silently fall back to the older methods. The demo [`learn/hybrid_kem.py`](rsa-lattice-2/code/learn/hybrid_kem.py) shows exactly what is exchanged. To switch it on and check it with real tools, see the [HTTPS](rsa-lattice-3/code/https/README.md) and [SSH](rsa-lattice-3/code/ssh/README.md) examples, including tools that check any website or SSH server.

## Step 4. Plan signatures and certificates next

Signatures prove who sent something and that it has not been changed. A signature cannot be recorded today and forged later in the same way, because it only has to resist forgery while it is being checked. That makes signatures less urgent than key exchange, but they are slower to change, because a certificate depends on the whole chain above it, from the certificate authority down to every client that checks it.

The replacement for most uses is ML-DSA ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)). For things that must be trusted for many years and are hard to update, such as root certificates and device firmware, consider SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)), which is built on hash functions rather than lattices and so does not depend on the same mathematics. The [release-signing example](rsa-lattice-3/code/sign-a-release/README.md) shows both with OpenSSL. Two deadlines matter here. [Google has announced](https://blog.google/security/keeping-https-connections-safe-in-chrome/) that Chrome will stop trusting certificate authorities that use the P-256 elliptic curve from 15 March 2027 [Confirmed], and NIST plans to deprecate RSA and elliptic-curve signatures by 2030 and disallow them by 2035 ([NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/ipd)) [Confirmed].

## Step 5. Test the larger keys before you rely on them

The new keys and signatures are much larger than the ones they replace. An ML-KEM-768 public key is 1,184 bytes where an X25519 key is 32, and an ML-DSA-65 signature is 3,309 bytes where an Ed25519 signature is 64 and an RSA-2048 signature is 256 ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)) [Confirmed]. Run [`learn/sizes.py`](rsa-lattice-2/code/learn/sizes.py) for the full table.

Larger messages break things that were built with small ones in mind. Before switching, test handshakes through every load balancer, firewall and proxy on the path, check that your hardware security modules and smart cards support the new algorithms, check how much bigger your certificate chains and login tokens become, and check devices with little memory or slow links.

## Step 6. Retire RSA last

Keep the classical algorithms running alongside the new ones until the new ones have proven themselves in your environment. Hybrid mode does this automatically for key exchange. For signatures it can mean issuing both kinds of certificate for a while. Only remove RSA and elliptic-curve support once the inventory from Step 1 shows that nothing still depends on it, and aim to finish before NIST's 2035 deadline. Any remaining 1024-bit RSA keys should go now, whatever the quantum timeline, because they are weak even against ordinary computers.

## Step 7. Build in crypto-agility throughout

Crypto-agility is the ability to switch encryption methods quickly. Lattice cryptography is new, and it is not proven unbreakable; nothing in cryptography is. If a weakness is found, the next migration should take weeks, not years. In practice that means the choice of algorithm is a configuration setting, not something written into code; every system can report which algorithms it is using; contracts require vendors to support the new standards and to keep up with future ones; and the inventory from Step 1 is kept up to date instead of being a one-off project.

## What comes next in this guide

Part 2, **Implement**, is now available in [`rsa-lattice-3/`](rsa-lattice-3/code/README.md): Steps 3 and 4 as examples you can run with real tools. Part 3, **Migrate**, will add the scanner and templates for Steps 1 and 2. Part 4, **Stay current**, will track which products support the new standards.
