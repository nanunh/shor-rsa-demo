# FastAPI over post-quantum HTTPS

A small FastAPI app whose HTTPS uses the hybrid **X25519MLKEM768** key exchange: classic X25519 and lattice ML-KEM-768 together. This protects **Job 1**, agreeing on the secret key, against "harvest now, decrypt later". **Job 2**, the certificate, stays classic (ECDSA P-256), because browsers don't accept ML-DSA certificates yet.

The app runs on port **7654**.

## 1. Check your SSL versions

ML-KEM needs **OpenSSL 3.5 or later** (and OpenSSH 10.0 or later for SSH). Check what your machine has:

```bash
lsb_release -ds
openssl version
python3 -c "import ssl, sys; print(sys.version.split()[0], ssl.OPENSSL_VERSION)"
ssh -V
```

Result on our development machine:

| Tool | Version found | Needed | Supports ML-KEM? |
|---|---|---|---|
| Operating system | Ubuntu 22.04.5 LTS | | |
| OpenSSL | 3.0.2 | 3.5+ | No |
| Python's SSL (Python 3.10.12) | OpenSSL 3.0.2 | 3.5+ | No |
| OpenSSH | 8.9p1 | 10.0+ | No |

**An upgrade is needed.** Ubuntu 22.04 and 24.04 ship OpenSSL 3.0. Only Ubuntu 26.04 LTS and Debian 13 ship OpenSSL 3.5.

## 2. How we upgrade: Docker, not the system

Replacing the system OpenSSL is risky, because apt, ssh, curl and most of the system depend on it. Instead, the app runs in a `python:3.13-slim-trixie` container: **Debian 13 + Python 3.13 + OpenSSL 3.5**. Python's `ssl` module, and so uvicorn, uses that OpenSSL.

The host stays unchanged, and deleting the container undoes everything.

Check that Docker works and that the image has OpenSSL 3.5:

```bash
docker ps
docker run --rm python:3.13-slim-trixie python -c "import ssl; print(ssl.OPENSSL_VERSION)"
# expect: OpenSSL 3.5.x
```

## 3. Files

| File | What it does |
|---|---|
| `app/main.py` | The FastAPI app. Needs no crypto code. |
| `openssl-pq.cnf` | **The Job 1 setting:** `Groups = X25519MLKEM768:X25519:prime256v1`, hybrid first with classic fallbacks. It's loaded through `OPENSSL_CONF`. |
| `start.sh` | Makes a self-signed ECDSA certificate on first start, then runs uvicorn with TLS on port 7654. |
| `Dockerfile` | Debian 13 + Python 3.13 + OpenSSL 3.5. |
| `check.sh` | Proves which key exchange is negotiated. |

## 4. Run it

```bash
cd ~/Documents/github-repo/shor-rsa-demo/rsa-lattice-3/code/fastapi-pq
docker rm -f fastapi-pq 2>/dev/null          # remove any old copy (avoids "name already in use")
docker build -t fastapi-pq .
docker run -d --name fastapi-pq -p 7654:7654 fastapi-pq
./check.sh
```

Expected output:

```text
1) Modern client (offers hybrid lattice):
Negotiated TLS1.3 group: X25519MLKEM768
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
Protocol: TLSv1.3

2) Old client (classic X25519 only), should still connect:
Peer Temp Key: X25519, 253 bits

3) The app itself:
{"openssl":"OpenSSL 3.5.10 ...","job_1_key_exchange":"X25519MLKEM768 (hybrid: X25519 + ML-KEM-768), ...", ...}
```

- **1** shows that Job 1 is quantum-safe: modern clients get the lattice hybrid.
- **2** shows that old clients still connect, using the classic fallback.
- **3** is fetched by the host's `curl`, which uses OpenSSL 3.0. That's another old client, and it still works.

## 5. See it in the browser

1. Open **https://localhost:7654/crypto** in Chrome.
2. Accept the certificate warning: click "Advanced", then "Proceed". It's a self-signed test certificate.
3. Press **F12** and open the **Security** tab. It should show **Key exchange: X25519MLKEM768**.

The API docs are at **https://localhost:7654/docs**.

## 6. Stop and clean up

```bash
docker rm -f fastapi-pq      # stop and remove the container
docker rmi fastapi-pq        # remove the image
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `Conflict. The container name "/fastapi-pq" is already in use` | An old container exists. Run `docker rm -f fastapi-pq`, then `docker run` again. |
| `port is already allocated` | Another program uses 7654. Pick another port, e.g. 7700: `docker run -d --name fastapi-pq -e PORT=7700 -p 7700:7700 fastapi-pq`, then `./check.sh fastapi-pq 7700`. |
| `permission denied ... docker.sock` | Your user isn't in the `docker` group. Use `sudo`, or run `sudo usermod -aG docker $USER` and log in again. |
| `check.sh` prints nothing for step 1 | The container isn't running. See `docker ps -a` and `docker logs fastapi-pq`. |

## For a real server later

- **Easiest:** use Ubuntu 26.04 LTS or Debian 13. They have OpenSSL 3.5, so the same `openssl-pq.cnf` works without Docker.
- **Behind nginx:** keep uvicorn on plain HTTP on localhost, and let an nginx built with OpenSSL 3.5 handle HTTPS with `ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;`. See [`../https/`](../https/).
- **Behind a load balancer or CDN:** HTTPS ends there, so switch on its post-quantum TLS policy. The app's own setting doesn't reach visitors.
- **Use a real certificate** (for example Let's Encrypt, RSA or ECDSA) instead of the self-signed one.
