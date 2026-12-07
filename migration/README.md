# Moving from RSA to lattice cryptography

This folder is a practical guide for teams that need to move their systems from RSA and elliptic-curve encryption to the new lattice-based standards, ML-KEM and ML-DSA, which the US National Institute of Standards and Technology (NIST) published in 2024. It is written for engineers who will do the work and for the technical leads who have to plan it and explain it upward.

The rest of this repository explains the threat. The [Shor demo](../README.md) shows, on a toy key, how a quantum computer could be used to hack RSA, and the [Technical Brief](../TECHNICAL-BRIEF.md) sets out where things stand in December 2026. This folder is about the response: what replaces RSA, why it holds up, and how to switch without breaking anything.

> Everything in `learn/` is teaching code. It is written to be read, not to protect anything: it is slow, and it does not defend against timing attacks. For real systems, use the production tools covered in `implement/`.

## How the guide is organised

The guide comes in four parts, and they are being released one at a time.

| Part | What it gives you | Status |
|---|---|---|
| **[Learn](learn/)** | [Technical Brief 2](learn/TECHNICAL-BRIEF-2.md) and runnable demos that show how lattice encryption works, with numbers small enough to check by hand, followed by the real standards side by side with RSA. | Available |
| **Implement** | Working examples for each new standard, from a hello world to a real deployment, using real tools. | Coming next |
| **Migrate** | A scanner that finds RSA and elliptic-curve keys in your systems, plus templates for inventory, prioritisation and vendor questions. | Planned |
| **Stay current** | A dated tracker of which browsers, libraries, clouds and devices support the new standards. | Planned |

### What's coming next: working examples

The next part of the guide adds a folder of working examples for each of the three new standards. Each one starts with a hello world and builds, one step at a time, to a real deployment, using production tools such as OpenSSL, OpenSSH, Go and Java.

- **ML-KEM (agreeing on keys):** encrypting a file for a colleague, switching on post-quantum HTTPS and checking any website, post-quantum SSH, and the same code in Python, Go and Java.
- **ML-DSA (everyday signatures):** signing a software release, and building HTTPS certificates with ML-DSA.
- **SLH-DSA (long-lived signatures):** signing device firmware, and a root certificate authority that will be trusted for decades.

The method behind all four parts is in the **[Migration Playbook](PLAYBOOK.md)**, which explains the seven steps in the order we recommend taking them.

## Learn: run the demos

The demos need **Python 3.9 or later**, because the two ML-KEM and ML-DSA libraries do. (The Shor demo at the top of the repository runs on 3.8.) Everything installs into a local virtual environment, `.venv/` inside the repository folder, not into your global Python. Delete that folder to remove it.

They have been tested on Linux with Python 3.9 and 3.13, starting from a clean copy of the repository and following the steps below. They have not yet been tested on macOS or Windows, but they use only plain Python with no system-specific code, and they print plain ASCII text, so they should behave the same there. If you run them on macOS or Windows, please report the result in a GitHub issue.

**Linux and macOS**

On macOS, `python3` comes with Apple's Command Line Tools, or you can install it from [python.org](https://www.python.org/downloads/) or with Homebrew (`brew install python`). On Linux, use your distribution's `python3` package; Debian and Ubuntu also need `python3-venv`.

```bash
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r migration/requirements.txt
python migration/learn/lwe_by_hand.py
python migration/learn/mlkem_demo.py
python migration/learn/mldsa_demo.py
python migration/learn/slhdsa_demo.py
python migration/learn/hybrid_kem.py
python migration/learn/sizes.py
```

**Windows (PowerShell)**

Install Python from [python.org](https://www.python.org/downloads/windows/), which also installs the `py` launcher used below.

```powershell
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r migration\requirements.txt
python migration\learn\lwe_by_hand.py
python migration\learn\mlkem_demo.py
python migration\learn\mldsa_demo.py
python migration\learn\slhdsa_demo.py
python migration\learn\hybrid_kem.py
python migration\learn\sizes.py
```

If PowerShell refuses to run the activate script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.venv\Scripts\activate.bat` from the Command Prompt instead.

If you already set up the Shor demo, just activate the same `.venv` and run the `pip install` line again to add the two new libraries.

For the full explanation behind the demos, read **[Technical Brief 2: Why lattices survive Shor](learn/TECHNICAL-BRIEF-2.md)**, the in-depth companion to the second LinkedIn article. It walks through the output of `lwe_by_hand.py` number by number.

Each demo tells a short story and prints every value along the way.

1. **`lwe_by_hand.py`: lattice encryption by hand.** Alice hides a secret of four numbers inside eight equations, and every equation has a small error added to it. Bob uses her public equations to send her the letter "A" one bit at a time, and Alice reads it back because the errors are small enough to round away. Eve then tries to solve the equations with ordinary school algebra and gets the wrong secret. When the demo removes the errors, the same algebra finds the secret immediately. That one comparison is the core idea behind ML-KEM: the small errors are the whole defence.
2. **`mlkem_demo.py`: the real standard for agreeing on keys.** Alice, Bob and Eve repeat the story with ML-KEM-768 ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)). Bob and Alice end up with the same 32-byte key, and Eve, who recorded everything, has no number to factor and no cycle length to find.
3. **`mldsa_demo.py`: the real standard for signatures.** Alice signs the instruction "Pay Bob $100" with ML-DSA-65 ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)). The signature checks out, and a forged "Pay Bob $900" is rejected.
4. **`slhdsa_demo.py`: the conservative backup for signatures.** A device maker signs a thermostat firmware update with SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)), which relies only on hash functions rather than lattices. The device installs the genuine update and rejects a tampered one, and the demo shows the price: a 32-byte public key, but signatures of 7,856 or 17,088 bytes and slow signing.
5. **`hybrid_kem.py`: what browsers actually do today.** The demo combines the familiar X25519 key exchange with ML-KEM-768, in the same layout that Chrome and other browsers use ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)), so that an attacker would have to break both to read the traffic.
6. **`sizes.py`: the cost.** A table compares the size of the new keys and signatures with the RSA and elliptic-curve ones they replace. The lattice ones are 3 to 18 times larger than RSA-2048 and 24 to 81 times larger than X25519 and Ed25519, which is the main practical hurdle in any migration.

To run the tests for this folder, on any of the three systems:

```bash
python -m unittest discover -s migration/tests
```

The tests check the toy scheme, check the X25519 code against the official test values in [RFC 7748](https://www.rfc-editor.org/rfc/rfc7748), and check that the ML-KEM, ML-DSA and SLH-DSA key, ciphertext and signature sizes match the published standards.

## Credits

The ML-KEM and ML-DSA demos use [kyber-py](https://github.com/GiacomoPope/kyber-py) and [dilithium-py](https://github.com/GiacomoPope/dilithium-py) by Giacomo Pope, pure-Python implementations of FIPS 203 and FIPS 204 written for study. The SLH-DSA demo uses [slh-dsa](https://github.com/colinxu2020/slhdsa) by Colinxu2020, a Python implementation of FIPS 205.
