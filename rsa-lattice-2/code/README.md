# Moving from RSA to lattice cryptography

## What this part covers

This second part of the series is about **the replacement**: what replaces RSA, why Shor's algorithm doesn't break it, and what the switch costs.

- **How lattice encryption works:** `lwe_by_hand.py` hides a secret in equations with small errors, with numbers small enough to check by hand (this code; [Technical Brief 2, section 3](../technical-brief.md#3-the-replacement-hides-its-secret-in-noise)).
- **Why Shor's algorithm doesn't break it:** RSA hides a repeating pattern that a quantum computer can find; the errors leave no pattern to find. In the demo, Eve's algebra fails until the errors are removed ([Technical Brief 2, section 3](../technical-brief.md#3-the-replacement-hides-its-secret-in-noise)).
- **The real standards:** ML-KEM for agreeing on keys, ML-DSA for everyday signatures, SLH-DSA as a hash-based backup, and the hybrid X25519 + ML-KEM exchange that browsers use (this code; [Technical Brief 2, section 7](../technical-brief.md#7-the-new-algorithms-at-a-glance)).
- **What the switch costs:** keys and signatures 3 to 18 times larger than RSA-2048's and 24 to 81 times larger than elliptic-curve ones (`sizes.py`; [Technical Brief 2, section 5](../technical-brief.md#5-what-the-switch-costs)).

It does not cover how RSA is broken; that is [`rsa-lattice-1/`](../../rsa-lattice-1/code/README.md). It also does not cover switching on the new standards with real tools such as OpenSSL and SSH; that is [`rsa-lattice-3/`](../../rsa-lattice-3/code/README.md). The order in which to do the work is in the [Migration Playbook](../../PLAYBOOK.md).

## About this guide

This folder is a practical guide for teams that need to move their systems from RSA and elliptic-curve encryption to the new lattice-based standards, ML-KEM and ML-DSA, which the US National Institute of Standards and Technology (NIST) published in 2024. It is written for engineers who will do the work and for the technical leads who have to plan it and explain it upward.

The rest of this repository explains the threat. The [Shor demo](../../rsa-lattice-1/code/README.md) shows, on a toy key, how a quantum computer could be used to hack RSA, and the [Technical Brief](../../TECHNICAL-BRIEF.md) sets out where things stand in December 2026. This folder is about the response: what replaces RSA, why it holds up, and how to switch without breaking anything.

> Everything in `learn/` is teaching code. It is written to be read, not to protect anything: it is slow, and it does not defend against timing attacks. For real systems, use production tools; working examples with them are in [`rsa-lattice-3/`](../../rsa-lattice-3/code/README.md).

## How the guide is organised

The guide comes in four parts, and they are being released one at a time.

| Part | What it gives you | Status |
|---|---|---|
| **[Learn](learn/)** | [Technical Brief 2](../technical-brief.md) and runnable demos that show how lattice encryption works, with numbers small enough to check by hand, followed by the real standards side by side with RSA. | Available |
| **[Implement](../../rsa-lattice-3/code/README.md)** | Working examples with real tools: post-quantum HTTPS and SSH switched on, a file encrypted with ML-KEM, a release signed with ML-DSA, and tools to check any website or SSH server. | Available |
| **Migrate** | A scanner that finds RSA and elliptic-curve keys in your systems, plus templates for inventory, prioritisation and vendor questions. | Planned |
| **Stay current** | A dated tracker of which browsers, libraries, clouds and devices support the new standards. | Planned |

### Implement: the working examples

The working examples are in **[`rsa-lattice-3/`](../../rsa-lattice-3/code/README.md)**. They use the OpenSSL, OpenSSH and nginx that ship with current Linux distributions (OpenSSL 3.5+ and OpenSSH 10+, for example Ubuntu 26.04 LTS or Debian 13), with nothing compiled from source:

- **hello worlds** for ML-KEM, ML-DSA and SLH-DSA with the `openssl` command;
- **post-quantum HTTPS**: a test server, nginx switched on with one line, and a tool that checks any website;
- **post-quantum SSH**: proof that the hybrid exchange is negotiated, a tool that checks any server, and a server configuration;
- **encrypting a file** for a colleague with ML-KEM, and **signing a software release** with ML-DSA.

Still to come: the same examples in Python, Go and Java, HTTPS certificates signed with ML-DSA, and an SLH-DSA root certificate authority.

The method behind all four parts is in the **[Migration Playbook](../../PLAYBOOK.md)**, which explains the seven steps in the order we recommend taking them.

## Learn: run the demos

The demos need **Python 3.9 or later**, because the two ML-KEM and ML-DSA libraries do. (The Shor demo in `rsa-lattice-1/` runs on 3.8.) Everything installs into a local virtual environment, `.venv/` inside the repository folder, not into your global Python. Delete that folder to remove it.

They have been tested on Linux with Python 3.9 and 3.13, starting from a clean copy of the repository and following the steps below. They have not yet been tested on macOS or Windows, but they use only plain Python with no system-specific code, and they print plain ASCII text, so they should behave the same there. If you run them on macOS or Windows, please report the result in a GitHub issue.

**Linux and macOS**

On macOS, `python3` comes with Apple's Command Line Tools, or you can install it from [python.org](https://www.python.org/downloads/) or with Homebrew (`brew install python`). On Linux, use your distribution's `python3` package; Debian and Ubuntu also need `python3-venv`.

```bash
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r rsa-lattice-1/code/requirements.txt -r rsa-lattice-2/code/requirements.txt
python rsa-lattice-2/code/learn/lwe_by_hand.py
python rsa-lattice-2/code/learn/mlkem_demo.py
python rsa-lattice-2/code/learn/mldsa_demo.py
python rsa-lattice-2/code/learn/slhdsa_demo.py
python rsa-lattice-2/code/learn/hybrid_kem.py
python rsa-lattice-2/code/learn/sizes.py
```

**Windows (PowerShell)**

Install Python from [python.org](https://www.python.org/downloads/windows/), which also installs the `py` launcher used below.

```powershell
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r rsa-lattice-1\code\requirements.txt -r rsa-lattice-2\code\requirements.txt
python rsa-lattice-2\code\learn\lwe_by_hand.py
python rsa-lattice-2\code\learn\mlkem_demo.py
python rsa-lattice-2\code\learn\mldsa_demo.py
python rsa-lattice-2\code\learn\slhdsa_demo.py
python rsa-lattice-2\code\learn\hybrid_kem.py
python rsa-lattice-2\code\learn\sizes.py
```

If PowerShell refuses to run the activate script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.venv\Scripts\activate.bat` from the Command Prompt instead.

If you already set up the Shor demo, just activate the same `.venv` and run the `pip install` line again to add the two new libraries.

For the full explanation behind the demos, read **[Technical Brief 2: Why lattices survive Shor](../technical-brief.md)**, the in-depth companion to the second LinkedIn article. It walks through the output of `lwe_by_hand.py` number by number.

Each demo tells a short story and prints every value along the way.

1. **`lwe_by_hand.py`: lattice encryption by hand.** Alice hides a secret of four numbers inside eight equations, and every equation has a small error added to it. Bob uses her public equations to send her the letter "A" one bit at a time, and Alice reads it back because the errors are small enough to round away. Eve then tries to solve the equations with ordinary school algebra and gets the wrong secret. When the demo removes the errors, the same algebra finds the secret immediately. That one comparison is the core idea behind ML-KEM: the small errors are the whole defence.
2. **`mlkem_demo.py`: the real standard for agreeing on keys.** Alice, Bob and Eve repeat the story with ML-KEM-768 ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)). Bob and Alice end up with the same 32-byte key, and Eve, who recorded everything, has no number to factor and no cycle length to find.
3. **`mldsa_demo.py`: the real standard for signatures.** Alice signs the instruction "Pay Bob $100" with ML-DSA-65 ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)). The signature checks out, and a forged "Pay Bob $900" is rejected.
4. **`slhdsa_demo.py`: the conservative backup for signatures.** A device maker signs a thermostat firmware update with SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)), which relies only on hash functions rather than lattices. The device installs the genuine update and rejects a tampered one, and the demo shows the price: a 32-byte public key, but signatures of 7,856 or 17,088 bytes and slow signing.
5. **`hybrid_kem.py`: what browsers actually do today.** The demo combines the familiar X25519 key exchange with ML-KEM-768, in the same layout that Chrome and other browsers use ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)), so that an attacker would have to break both to read the traffic.
6. **`sizes.py`: the cost.** A table compares the size of the new keys and signatures with the RSA and elliptic-curve ones they replace. The lattice ones are 3 to 18 times larger than RSA-2048 and 24 to 81 times larger than X25519 and Ed25519, which is the main practical hurdle in any migration.

To run the tests for this folder, on any of the three systems:

```bash
python -m unittest discover -s rsa-lattice-2/code/tests
```

The tests check the toy scheme, check the X25519 code against the official test values in [RFC 7748](https://www.rfc-editor.org/rfc/rfc7748), and check that the ML-KEM, ML-DSA and SLH-DSA key, ciphertext and signature sizes match the published standards.

## Credits

The ML-KEM and ML-DSA demos use [kyber-py](https://github.com/GiacomoPope/kyber-py) and [dilithium-py](https://github.com/GiacomoPope/dilithium-py) by Giacomo Pope, pure-Python implementations of FIPS 203 and FIPS 204 written for study. The SLH-DSA demo uses [slh-dsa](https://github.com/colinxu2020/slhdsa) by Colinxu2020, a Python implementation of FIPS 205.
