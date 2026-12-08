# Summary: FastAPI with post-quantum (lattice) key exchange

This is a sample FastAPI app that uses the new lattice key exchange (Job 1). It has been tested and works. The machine's OpenSSL was too old, so the upgrade was done inside Docker rather than on the computer itself.

## SSL versions on this machine

| Tool | Version | Needed | Supports ML-KEM? |
|---|---|---|---|
| OpenSSL | 3.0.2 | 3.5+ | No |
| Python's SSL (Python 3.10) | OpenSSL 3.0.2 | 3.5+ | No |
| OpenSSH | 8.9 | 10.0+ | No |

**An upgrade is needed.** The system is Ubuntu 22.04, and Ubuntu 24.04 also has OpenSSL 3.0. Only Ubuntu 26.04 or Debian 13 ship OpenSSL 3.5.

## How the upgrade was done

Replacing OpenSSL on the computer could break apt, ssh and many other programs, because most of the system depends on it. So the upgrade was done **inside Docker**. The app runs in a container with **Debian 13, Python 3.13 and OpenSSL 3.5.10**. The computer is unchanged, and deleting the container undoes everything.

## The app

It's in `rsa-lattice-3/code/fastapi-pq/`:

| File | What it does |
|---|---|
| `app/main.py` | A normal FastAPI app. It needs **no crypto code**. |
| `openssl-pq.cnf` | The Job 1 setting: `Groups = X25519MLKEM768:X25519:prime256v1` (lattice hybrid first, old methods as fallback) |
| `start.sh` | Makes a test certificate (classic ECDSA, for Job 2) and starts HTTPS on port **7654** |
| `Dockerfile` | Builds the container with OpenSSL 3.5 |
| `check.sh` | Shows which key exchange is actually used |
| `README.md` | All the steps, plus troubleshooting |

## Test results

```text
1) Modern client:      Negotiated TLS1.3 group: X25519MLKEM768   ← lattice is used
2) Old client:         Peer Temp Key: X25519                     ← old clients still connect
3) The app (via curl): {"openssl":"OpenSSL 3.5.10", ...}
```

Modern clients get quantum-safe Job 1, and old clients still work. The computer's own `curl`, which uses OpenSSL 3.0, could still fetch the page.

## Steps to run it

```bash
cd ~/Documents/github-repo/shor-rsa-demo/rsa-lattice-3/code/fastapi-pq
docker rm -f fastapi-pq 2>/dev/null          # remove any old copy (avoids "name already in use")
docker build -t fastapi-pq .
docker run -d --name fastapi-pq -p 7654:7654 fastapi-pq
./check.sh
```

To see it in the browser:

1. Open **https://localhost:7654/crypto** in Chrome.
2. Accept the certificate warning: click "Advanced", then "Proceed". It's a self-signed test certificate.
3. Press **F12** and open the **Security** tab. It should show **Key exchange: X25519MLKEM768**.

The API docs are at **https://localhost:7654/docs**.

To stop and remove it:

```bash
docker rm -f fastapi-pq
docker rmi fastapi-pq
```

## For a real server later

- **Easiest:** use Ubuntu 26.04 or Debian 13. They have OpenSSL 3.5, so Docker isn't needed.
- **Behind Nginx:** put an Nginx built with OpenSSL 3.5 in front of the app, using the setting in `rsa-lattice-3/code/https/`.
- **Behind a load balancer or CDN:** turn on its post-quantum setting, because that's where HTTPS happens.
