# Post-quantum SSH: prove it is on, and check any server

SSH sessions carry passwords, commands and files, and they can be recorded today and decrypted later. OpenSSH 10.0 and later already prefer the hybrid key exchange `mlkem768x25519-sha256` (ML-KEM-768 combined with X25519) when both ends support it. This example proves that, and shows how to make it explicit on a server. This is [Step 3 of the Playbook](../../../PLAYBOOK.md#step-3-switch-key-exchange-to-hybrid-mode-first).

```bash
rsa-lattice-3/code/ssh/run.sh             # all three parts
rsa-lattice-3/code/ssh/run.sh --offline   # skip part 3 (a public server)
```

## 1. A private SSH server that accepts only the hybrid exchange

The script creates its own host key, user key and configuration in a temporary folder, and starts `sshd` as your ordinary user on `127.0.0.1:2222`. It does not touch the system's SSH service or your `~/.ssh` folder. The key line of its configuration is:

```text
KexAlgorithms mlkem768x25519-sha256
```

`sshd` must be given its configuration file as an absolute path (`sshd -f /full/path/sshd_config`), because it changes to `/` before starting each session; with a relative path, every connection is dropped straight away.

## 2. Connect, and prove which key exchange was used

```text
  From ssh -v:  kex: algorithm: mlkem768x25519-sha256
  Command ran:  logged in as reader
  A client offering only classical curve25519-sha256:
    refused: no matching key exchange method found
```

`ssh -v` prints the negotiated key exchange in its `kex: algorithm:` line. You can use the same check on any connection: `ssh -v you@yourserver 2>&1 | grep 'kex: algorithm'`.

## 3. Check any server

[`check-server.sh`](check-server.sh) starts a connection, reads the key exchange, and stops before logging in, so it needs no account:

```bash
rsa-lattice-3/code/ssh/check-server.sh github.com
```

```text
  github.com:22                post-quantum      (mlkem768x25519-sha256)
```

GitHub's SSH service is post-quantum, although its website was not yet on 7 December 2026 (see [`../https/`](../https/)). The same organisation can be at different stages on different services, which is why the inventory in [Playbook Step 1](../../../PLAYBOOK.md#step-1-take-an-inventory) lists each one.

## On a real server

[`sshd-pq.conf`](sshd-pq.conf) is a drop-in file for `/etc/ssh/sshd_config.d/`. Stage 1 puts the hybrid exchanges first and keeps classical `curve25519-sha256` last for older clients; stage 2, once every client is new enough, removes the classical fallback. Check the configuration with `sudo sshd -t`, and keep your current session open while you test a new connection, so that a mistake cannot lock you out.

**Tested on** Ubuntu 26.04 LTS (OpenSSH 10.2p1) and Debian 13 (OpenSSH 10.0p2), 7 December 2026.
