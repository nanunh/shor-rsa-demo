# shor-rsa-demo

Runnable, step-by-step code on the quantum threat to RSA and what replaces it. Each idea is shown first with numbers small enough to check by hand, then with the real standards, and finally switched on with the real tools that run on Linux servers. Every demo prints its values along the way.

The repository follows a series of LinkedIn posts. Post 1 shows how Shor's algorithm could be used to hack RSA, with the quantum step simulated on an ordinary computer. Post 2 shows how the new lattice-based standards hide their secrets so that the same attack has nothing to work on. Post 3 switches the new standards on with real tools. None of it breaks real keys: real 2048-bit RSA keys remain far beyond any quantum computer today.

> The Python code in `rsa-lattice-1/` and `rsa-lattice-2/` is teaching code. It is slow, uses tiny numbers and does not defend against timing attacks. Do not use it to protect anything. The examples in `rsa-lattice-3/` use production tools (OpenSSL, OpenSSH, nginx), but they are examples, not a hardened product.

## What's in this repository

There is one folder per post. Read in order, they go from **the threat** to **the replacement**, then to **switching it on** and **running the migration**. Each folder has its own `README.md`, which describes everything in it and where to start. Inside, a `technical-brief.md` gives the in-depth explanation and a `code/` folder holds the demos or examples, with their own README.

**Shared files, at the top of the repository**

```
README.md            this page
TECHNICAL-BRIEF.md   Post 1 brief: the state of RSA in December 2026
PLAYBOOK.md          the 7-step migration method, used by every release
lattice-glossary.md  glossary of post-quantum terms, and how ML-KEM works inside
images/              figures for the Post 1 brief
LICENSE              MIT
```

The **[Migration Playbook](PLAYBOOK.md)** is the method behind all four folders: seven steps for moving an organisation from RSA and elliptic-curve encryption to the new standards, in the order we recommend.

### [`rsa-lattice-1/`](rsa-lattice-1/): the threat (Post 1, published)

**The question it answers:** can a quantum computer really break RSA, and how?

**What it covers:** the problem. That means how RSA works and how it would be broken (the demo), and how close that is and why to start preparing (the Technical Brief). It does not cover lattices at all; the replacement starts in `rsa-lattice-2/`.

```
rsa-lattice-1/
├── README.md            what is in this folder and where to start
├── technical-brief.md   the state of RSA in Dec 2026: rumours vs facts, the RSA-896 break, an action plan
└── code/                Shor's algorithm against a toy key (n = 3233 = 61 × 53)
    ├── README.md        how to run it, what it prints, how the attack works, toy vs real
    ├── demo.py          Alice makes a key, Bob encrypts "A", Eve factors n and reads it
    ├── shor_rsa/        toy RSA · cycle-length finding (simulated quantum) · Eve's attack
    └── tests/           unittest suite
```

**The takeaway:** finding the cycle length is the only step that needs a quantum computer; everything else is fast classical math.
Start with [the folder's README](rsa-lattice-1/README.md). Read the [Technical Brief](TECHNICAL-BRIEF.md), or the [Executive Brief on LinkedIn](https://www.linkedin.com/pulse/executive-brief-what-rsa-rumours-mean-your-nanu-swamy-ypwrc/) for leadership. Run [the Shor demo](rsa-lattice-1/code/README.md).

### [`rsa-lattice-2/`](rsa-lattice-2/): the replacement (Post 2)

**The question it answers:** what replaces RSA, and why doesn't Shor's algorithm break it?

**What it covers:** the replacement. That means how lattice encryption works and why Shor's algorithm has nothing to attack, the real standards ML-KEM, ML-DSA and SLH-DSA (and the hybrid exchange browsers use), and what the switch costs in size. It does not cover breaking RSA (`rsa-lattice-1/`) or switching on the new standards with real tools (`rsa-lattice-3/`).

```
rsa-lattice-2/
├── README.md            what is in this folder and where to start
├── technical-brief.md   why lattices survive Shor, what the switch costs, the new algorithms at a glance
└── code/                pure-Python teaching demos
    ├── README.md        the migration guide: setup, and what each demo shows
    ├── learn/           lattice encryption by hand · ML-KEM · ML-DSA · SLH-DSA · hybrid X25519 + ML-KEM · sizes
    └── tests/           unittest suite
```

**The takeaway:** the secret is hidden in small errors, so there is no repeating pattern for a quantum computer to find. The price is size: the new keys and signatures are 3 to 81 times larger.
Start with [the folder's README](rsa-lattice-2/README.md). Read [Technical Brief 2: Why lattices survive Shor](rsa-lattice-2/technical-brief.md). Run [the demos](rsa-lattice-2/code/README.md).

### [`rsa-lattice-3/`](rsa-lattice-3/): switching it on (Post 3, examples ready)

**The question it answers:** how do I actually turn this on with real tools?

**What it covers:** using the replacement. That means switching on post-quantum HTTPS and SSH, encrypting a file and signing a release with the OpenSSL, OpenSSH and nginx that ship with current Linux distributions, and checking whether any website or SSH server already uses post-quantum key exchange. It does not explain how the algorithms work inside (`rsa-lattice-2/`). It needs Linux with OpenSSL 3.5+ and OpenSSH 10+, such as Ubuntu 26.04 LTS or Debian 13.

```
rsa-lattice-3/
├── README.md                     what is in this folder and where to start
├── rsa-to-lattice-explained.md   plain-language explainer: RSA's two jobs, and replacing it step by step
├── lattice-explainer.html        interactive briefing page for management
├── technical-brief.md            Technical Brief 3: what each example shows, with sources
└── code/                         working examples with OpenSSL, OpenSSH and nginx
    ├── README.md                 what you need, how to check your tools, what each example does
    ├── check-tools.sh            says whether this machine's OpenSSL, OpenSSH and nginx are new enough
    ├── hello-world/              ML-KEM, ML-DSA and SLH-DSA with the openssl command
    ├── https/                    post-quantum HTTPS: a test server, nginx switched on, check any website
    ├── ssh/                      post-quantum SSH: prove it is negotiated, check any server, server config
    ├── encrypt-a-file/           encrypt a file so only a colleague's ML-KEM key can open it
    ├── sign-a-release/           sign a software release with ML-DSA; reject tampered downloads
    └── tests/                    runs every example and checks the result
```

**The takeaway:** hybrid post-quantum HTTPS and SSH already work with the tools in current Linux distributions, and switching HTTPS on is one line of nginx configuration. This covers Steps 3 and 4 of the Playbook, and the long-lived data of Step 2. Start with [the folder's README](rsa-lattice-3/README.md). New to the topic? Read the [plain-language explainer](rsa-lattice-3/rsa-to-lattice-explained.md). For the detail, read [Technical Brief 3](rsa-lattice-3/technical-brief.md), or run [the examples](rsa-lattice-3/code/README.md).

### `rsa-lattice-4/`: running the migration (planned)

**The question it will answer:** how does an organisation plan and run the move?

```
rsa-lattice-4/
└── code/
    ├── scanner/            find every RSA and elliptic-curve key and certificate (CSV inventory), and check what servers negotiate
    ├── templates/          crypto inventory · prioritisation worksheet · vendor questionnaire · migration checklist
    ├── SUPPORT-TRACKER.md  a dated table of which browsers, libraries, clouds and hardware support ML-KEM and ML-DSA
    └── PITFALLS.md         handshake size, hardware security modules, login tokens, certificate chains, firmware
```

**The takeaway:** who owns the migration, the budget and the deadlines, and the questions to ask your teams. This covers Steps 1 and 2 of the Playbook, the inventory and the priorities.

## Set up (once)

You need **Python 3.9 or later** for everything (the Post 1 demo alone runs on 3.8). Everything installs into a local virtual environment, `.venv/` inside the repository folder, not into your global Python. Delete that folder to remove it.

**Linux / macOS**

```bash
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r rsa-lattice-1/code/requirements.txt -r rsa-lattice-2/code/requirements.txt
```

On Debian and Ubuntu, install `python3-venv` first.

**Windows (PowerShell)**

```powershell
git clone https://github.com/nanunh/shor-rsa-demo.git
cd shor-rsa-demo
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r rsa-lattice-1\code\requirements.txt -r rsa-lattice-2\code\requirements.txt
```

If PowerShell refuses to run the activate script, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use
`.venv\Scripts\activate.bat` from cmd instead.

Run `deactivate` when you're done. Next time, just activate again; no reinstall needed.

**Post 3** uses no Python. It needs Linux with OpenSSL 3.5+ and OpenSSH 10+ from your distribution's packages (for example Ubuntu 26.04 LTS or Debian 13); see [what you need](rsa-lattice-3/code/README.md#what-you-need).

## Run the demos

From the repository folder, with the environment activated. On Windows, write the paths with `\` instead of `/`.

**Post 1: Shor's algorithm against toy RSA** ([what each step means](rsa-lattice-1/code/README.md))

```bash
python rsa-lattice-1/code/demo.py                  # simulated quantum step
python rsa-lattice-1/code/demo.py --mode oracle    # quantum step as a black box; no numpy needed
```

**Post 2: lattice cryptography** ([what each demo shows](rsa-lattice-2/code/README.md#learn-run-the-demos))

```bash
python rsa-lattice-2/code/learn/lwe_by_hand.py     # lattice encryption by hand
python rsa-lattice-2/code/learn/mlkem_demo.py      # ML-KEM: agreeing on a key
python rsa-lattice-2/code/learn/mldsa_demo.py      # ML-DSA: signatures
python rsa-lattice-2/code/learn/slhdsa_demo.py     # SLH-DSA: hash-based signatures
python rsa-lattice-2/code/learn/hybrid_kem.py      # X25519 + ML-KEM, as browsers do it
python rsa-lattice-2/code/learn/sizes.py           # how much bigger the new keys are
```

**Post 3: switching it on with real tools** (Linux; [what each example does](rsa-lattice-3/code/README.md))

```bash
rsa-lattice-3/code/check-tools.sh                  # are this machine's tools new enough?
rsa-lattice-3/code/https/run.sh                    # post-quantum HTTPS with nginx
rsa-lattice-3/code/ssh/run.sh                      # post-quantum SSH
rsa-lattice-3/code/encrypt-a-file/run.sh           # encrypt a file with ML-KEM
rsa-lattice-3/code/sign-a-release/run.sh           # sign a release with ML-DSA
rsa-lattice-3/code/https/check-site.sh example.com # does a website use post-quantum key exchange?
```

## Run the tests

```bash
python -m unittest discover -s rsa-lattice-1/code/tests -t rsa-lattice-1/code -v
python -m unittest discover -s rsa-lattice-2/code/tests -v
rsa-lattice-3/code/tests/run-all.sh                 # Post 3 (Linux, OpenSSL 3.5+)
```

## Licence

[MIT](LICENSE).
