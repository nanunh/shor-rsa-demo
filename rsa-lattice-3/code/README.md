# Post 3: switching on post-quantum cryptography with real tools

## What this part covers

The first two parts explained the problem and the replacement. This part is about **using** the replacement: switching on post-quantum protection with the tools that already run on Linux servers, namely OpenSSL, OpenSSH and nginx. Every example works on your own machine, prints what it does, and proves the result.

| Example | What you do | Playbook step |
|---|---|---|
| [`hello-world/`](hello-world/) | Make ML-KEM, ML-DSA and SLH-DSA keys with OpenSSL, and use each once | background for all steps |
| [`https/`](https/) | Switch on post-quantum HTTPS in nginx, and check any website | [Step 3](../../PLAYBOOK.md#step-3-switch-key-exchange-to-hybrid-mode-first) |
| [`ssh/`](ssh/) | Run SSH with the hybrid ML-KEM key exchange, and check any server | [Step 3](../../PLAYBOOK.md#step-3-switch-key-exchange-to-hybrid-mode-first) |
| [`encrypt-a-file/`](encrypt-a-file/) | Encrypt a file so that only a colleague's ML-KEM key can open it | [Step 2](../../PLAYBOOK.md#step-2-prioritise-by-how-long-the-data-must-stay-secret) (long-lived data) |
| [`sign-a-release/`](sign-a-release/) | Sign a software release with ML-DSA, and check it before installing | [Step 4](../../PLAYBOOK.md#step-4-plan-signatures-and-certificates-next) |

It does not explain how the algorithms work inside; that is [`rsa-lattice-2/`](../../rsa-lattice-2/code/README.md). Where an example repeats a Post 2 teaching demo, it says so, so that you can compare the pure-Python version with the real tool.

## What you need

These examples use the tools from your Linux distribution's own packages, with nothing compiled from source. They need **OpenSSL 3.5 or later** (which added ML-KEM, ML-DSA and SLH-DSA) and **OpenSSH 10.0 or later** (which uses the hybrid `mlkem768x25519-sha256` key exchange by default).

| Distribution | OpenSSL | OpenSSH | Status |
|---|---|---|---|
| Ubuntu 26.04 LTS | 3.5.5 | 10.2p1 | tested |
| Debian 13 "trixie" | 3.5.10 | 10.0p2 | tested |
| Ubuntu 25.10 | 3.5.3 | 10.0p2 | should work (same major versions; not run end to end) |
| Ubuntu 24.04 LTS, Ubuntu 22.04 LTS | 3.0 | 9.6, 8.9 | **too old** |

Install the tools (Ubuntu and Debian):

```bash
sudo apt install openssl openssh-client openssh-server nginx curl
```

Installing `openssh-server` and `nginx` also starts the system's own SSH and web services. The examples do not use them: they run their own private copies on high ports as your ordinary user. If you do not want the system services running, stop and disable them with `systemctl` (the units are `ssh` and `nginx`, plus `ssh.socket` on recent Ubuntu releases).

Then check that your tools are new enough:

```bash
rsa-lattice-3/code/check-tools.sh
```

```text
  [ ok ]  openssl 3.5.5: has ML-KEM-768, ML-DSA-65, SLH-DSA-SHA2-128s and the X25519MLKEM768 TLS group
  [ ok ]  ssh 10.2p1: offers the hybrid key exchange mlkem768x25519-sha256
  [ ok ]  sshd (/usr/sbin/sshd): installed, from an OpenSSH that supports mlkem768x25519-sha256
  [ ok ]  nginx: built with OpenSSL 3.5.5, so it can offer X25519MLKEM768
  [ ok ]  curl: present (used to fetch a page over post-quantum HTTPS)
```

On a machine that is too old, it says which tool is missing and why, and every example stops with the same message rather than failing halfway.

## Run the examples

From the repository folder:

```bash
rsa-lattice-3/code/hello-world/ml-kem.sh
rsa-lattice-3/code/hello-world/ml-dsa.sh
rsa-lattice-3/code/hello-world/slh-dsa.sh
rsa-lattice-3/code/https/run.sh            # add --offline to skip checking public websites
rsa-lattice-3/code/ssh/run.sh              # add --offline to skip checking a public server
rsa-lattice-3/code/encrypt-a-file/run.sh
rsa-lattice-3/code/sign-a-release/run.sh
```

Each one works in its own temporary folder, needs no root access, and removes everything it created when it finishes, including any server it started.

Some examples also include small tools that you can use on their own:

| Tool | What it does |
|---|---|
| [`https/check-site.sh HOST`](https/check-site.sh) | Says whether a website uses post-quantum key exchange |
| [`ssh/check-server.sh HOST`](ssh/check-server.sh) | Says whether an SSH server uses post-quantum key exchange, without logging in |
| [`encrypt-a-file/pq-encrypt.sh`, `pq-decrypt.sh`](encrypt-a-file/) | Encrypt and decrypt a file with an ML-KEM key |
| [`sign-a-release/sign.sh`, `verify.sh`](sign-a-release/) | Sign a file and check its signature |
| [`https/nginx-pq.conf`](https/nginx-pq.conf), [`ssh/sshd-pq.conf`](ssh/sshd-pq.conf) | The configuration lines to switch it on for a real server |

## Run the tests

```bash
rsa-lattice-3/code/tests/run-all.sh            # everything local
rsa-lattice-3/code/tests/run-all.sh --online   # also checks a public website and SSH server
```

```text
  PASS  tools are new enough
  PASS  hello world: ML-KEM
  PASS  hello world: ML-DSA
  PASS  hello world: SLH-DSA
  PASS  encrypt a file
  PASS  HTTPS
  PASS  SSH
  PASS  sign a release
  10 passed, 0 failed        (with --online)
```

**Tested on** Ubuntu 26.04.1 LTS and Debian 13, from a clean install of the packages above, on 7 December 2026. Keys and signatures made by OpenSSL were also checked against the pure-Python libraries used in Post 2 (an OpenSSL ML-DSA signature verifies in dilithium-py, and OpenSSL decapsulates a kyber-py ML-KEM ciphertext to the same secret), which confirms that both implement the same standards.

> These are examples of how to switch on post-quantum protection, not a hardened product. On real servers, change one setting at a time, keep a session open while you test, and follow your organisation's change process.
