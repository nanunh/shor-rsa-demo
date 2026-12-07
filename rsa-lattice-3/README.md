# rsa-lattice-3: switching it on (Post 3)

**The question it answers:** how do I actually turn post-quantum protection on, with real tools?

This folder is the third part of the series. It covers **using** the replacement: post-quantum HTTPS and SSH, encrypting a file and signing a release, with the OpenSSL, OpenSSH and nginx that ship with current Linux distributions. It does not explain how the algorithms work inside; that is [`rsa-lattice-2/`](../rsa-lattice-2/).

## What's here

| File | What it is |
|---|---|
| [`technical-brief.md`](technical-brief.md) | Technical Brief 3, *Switching on post-quantum cryptography with the tools you already have*: why key exchange comes first, what each example shows, what can go wrong, and three things to do this month. |
| [`code/`](code/README.md) | The working examples: hello worlds for the three standards, post-quantum HTTPS with nginx, post-quantum SSH, file encryption with ML-KEM, release signing with ML-DSA, and tools to check any website or SSH server. Needs Linux with OpenSSL 3.5+ and OpenSSH 10+. |
| [`rsa-to-lattice-explained.md`](rsa-to-lattice-explained.md) | A plain-language explainer: what RSA does, its two jobs on a server, how to replace it step by step, and why it can't be removed fully yet. |
| [`lattice-explainer.html`](lattice-explainer.html) | An interactive briefing page for management. Download it and open it in a browser. |

## What's in this folder, in order

**The plain-language explainer**, [`rsa-to-lattice-explained.md`](rsa-to-lattice-explained.md), is for readers who are new to the topic or need to explain it to others. It describes what RSA does using the idea of a public padlock, and the two jobs it does on a server: agreeing on a secret key, and proving the server's identity. It then walks through replacing RSA on a server in eight steps, from making a list to switching on lattice key exchange for the website and SSH, testing, and finally replacing certificates. It explains why RSA can't be removed fully yet, and introduces ML-KEM, ML-DSA and SLH-DSA in everyday terms.

**The briefing page**, [`lattice-explainer.html`](lattice-explainer.html), tells the same story for management, on one interactive page. An animation follows one secure connection, lets an attacker record it, then jumps to 2035 when a quantum computer attacks the recording: with RSA alone the message is revealed, and with lattice key exchange added it stays locked. The page closes with the cost of the switch and a plan in three stages.

**Technical Brief 3** is the in-depth version for security and IT teams. It explains why key exchange comes before signatures: traffic recorded today can be decrypted later, but a signature only has to resist forgery while it is trusted. It then works through each example below, showing what the result means, where every byte of overhead comes from, and which claims are confirmed. It ends with what can go wrong in real deployments and three things to do this month.

**The code** in [`code/`](code/README.md) is a set of working examples that use the real tools from your Linux distribution, with nothing compiled from source. Each example runs in its own temporary folder, needs no root access, and cleans up after itself.

- [`code/check-tools.sh`](code/check-tools.sh) checks first whether this machine's OpenSSL, OpenSSH and nginx are new enough, by asking each tool which algorithms it supports.
- [`code/hello-world/`](code/hello-world/README.md) uses each of the three standards once with the `openssl` command, repeating the Post 2 demos with the production tool.
- [`code/https/`](code/https/README.md) switches on post-quantum HTTPS: a test server that accepts only the hybrid key exchange, then nginx switched on with one line of configuration, then a tool that checks whether any website already uses it.
- [`code/ssh/`](code/ssh/README.md) proves that SSH uses the hybrid key exchange, checks any SSH server without logging in, and provides a server configuration in two stages.
- [`code/encrypt-a-file/`](code/encrypt-a-file/README.md) encrypts a file so that only a colleague's ML-KEM key can open it, and shows a wrong key and a changed byte both being rejected. It is a clearly labelled recipe, because no packaged tool does this yet.
- [`code/sign-a-release/`](code/sign-a-release/README.md) signs a software release with ML-DSA and rejects two kinds of tampered download.
- [`code/tests/run-all.sh`](code/tests/run-all.sh) runs every example and checks its result.

## Start here

1. If you are new to the topic, read the [plain-language explainer](rsa-to-lattice-explained.md).
2. Check that your machine's tools are new enough, then run an example:

   ```bash
   rsa-lattice-3/code/check-tools.sh
   rsa-lattice-3/code/https/run.sh
   ```

3. Read [Technical Brief 3](technical-brief.md) for what the results mean, and [`code/README.md`](code/README.md) for every example.

**Previous:** [`rsa-lattice-2/`](../rsa-lattice-2/), the replacement.
