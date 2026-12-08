# FastAPI with signup and login over post-quantum HTTPS

A small FastAPI app with **signup, login, a protected account page and logout**, served over HTTPS that uses the hybrid **X25519MLKEM768** key exchange: classic X25519 and lattice ML-KEM-768 together. The app runs on port **7654**.

## Where lattice cryptography is used

**Not in the Python code.** It's used in the HTTPS connection, which OpenSSL builds before any FastAPI code runs:

```
  Browser                                                Server (container)
     │  ①  HTTPS handshake (OpenSSL)                           │
     │  ───── key share: X25519 + ML-KEM-768  ───────────▶    │  ← LATTICE (Job 1: make the secret key)
     │  ◀──── key share: X25519 + ML-KEM-768  ────────────    │
     │  ◀──── certificate (ECDSA)  ───────────────────────    │  ← Job 2: prove identity (classic)
     │                                                         │
     │  ②  App data, locked with that key (AES)               │
     │  ───── POST /login  email + password  ────────────▶    │  → FastAPI code runs
```

The setting is one line in `openssl-pq.cnf`:

```
Groups = X25519MLKEM768:X25519:prime256v1
```

Hybrid lattice first, then classic fallbacks for older clients. Every page, including the login form and the password inside it, travels through that tunnel automatically.

## What protects each part of the login system

| Part | Protected by | Quantum-safe? | Where |
|---|---|---|---|
| Password travelling over the network | HTTPS key exchange **X25519MLKEM768** (lattice) | Yes, for clients that support it | `openssl-pq.cnf` (OpenSSL) |
| Password stored in the database | **Argon2id** hash, never the password itself | Yes. Shor's algorithm doesn't break hashing. | `app/main.py` |
| "Logged in" session cookie | **HMAC-SHA256** signature with a server secret | Yes | `app/main.py` |
| Server identity (certificate) | ECDSA P-256 | Not yet. Browsers don't accept ML-DSA. | `start.sh` |

**Avoid** login tokens signed with **RS256 or ES256** (RSA or ECDSA JWTs), which many FastAPI tutorials use. They bring back the RSA weakness. Use HMAC (HS256) tokens or a signed session cookie, as this app does.

## 1. Check your SSL versions

ML-KEM needs **OpenSSL 3.5 or later**.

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

Replacing the system OpenSSL is risky, because apt, ssh, curl and most of the system depend on it. Instead, the app runs in a `python:3.13-slim-trixie` container: **Debian 13 + Python 3.13 + OpenSSL 3.5**. The host stays unchanged, and deleting the container undoes everything.

```bash
docker run --rm python:3.13-slim-trixie python -c "import ssl; print(ssl.OPENSSL_VERSION)"
# expect: OpenSSL 3.5.x
```

## 3. Files

| File | What it does |
|---|---|
| `app/main.py` | The FastAPI app: signup, login, account, logout, `/crypto`. No lattice code; it handles password hashing and session signing. |
| `openssl-pq.cnf` | **The lattice setting** (Job 1), loaded through `OPENSSL_CONF`. |
| `start.sh` | Makes a self-signed ECDSA certificate on first start, then runs uvicorn with TLS on port 7654. |
| `Dockerfile` | Debian 13 + Python 3.13 + OpenSSL 3.5. |
| `requirements.txt` | FastAPI, uvicorn, python-multipart (forms), argon2-cffi (password hashing). |
| `check.sh` | Proves the negotiated key exchange, then runs the login tests. |
| `smoke_test.py` | Signup, login, logout and tamper tests, run inside the container over the lattice connection. |

## 4. Run it

```bash
cd ~/Documents/github-repo/shor-rsa-demo/rsa-lattice-3/code/fastapi-pq
docker rm -f fastapi-pq 2>/dev/null          # remove any old copy (avoids "name already in use")
docker build -t fastapi-pq .
docker run -d --name fastapi-pq -p 7654:7654 -v fastapi-pq-data:/data fastapi-pq
./check.sh
```

`-v fastapi-pq-data:/data` keeps the users database and the session secret when the container is recreated. Leave it out for a throwaway test.

Expected output:

```text
1) Modern client (offers hybrid lattice):
Negotiated TLS1.3 group: X25519MLKEM768
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
Protocol: TLSv1.3

2) Old client (classic X25519 only), should still connect:
Peer Temp Key: X25519, 253 bits

3) The app itself:
{
    "openssl_version": "OpenSSL 3.5.10 1 Dec 2026",
    "openssl_has_ml_kem": true,
    "configured_key_exchange_groups": ["X25519MLKEM768", "X25519", "prime256v1"],
    ...
}

4) Signup, login and logout over the lattice-protected connection:
  [ok]  account page without login redirects to /login
  [ok]  signup rejects a short password
  [ok]  signup test-xxxx@example.com lands on /account
  [ok]  signing up the same email again is refused
  [ok]  logout returns to /login
  [ok]  login with wrong password is refused
  [ok]  login with right password lands on /account
  [ok]  tampered session cookie is rejected
```

- **1** proves that modern clients get the lattice hybrid.
- **2** proves that old clients still connect, using the classic fallback.
- **3** shows what the server can actually see: its OpenSSL version and the **configured** groups. Python can't see which group a single connection used, so the real proof is step 1 or the browser's Security tab.
- **4** runs the whole login flow from inside the container, whose client also uses OpenSSL 3.5 and so the lattice hybrid.

## 5. Try it in the browser

1. Open **https://localhost:7654**. Accept the certificate warning: click "Advanced", then "Proceed". It's a self-signed test certificate.
2. Click **Create an account**, enter an email and a password of at least 10 characters.
3. You land on **My account**, which shows the table of what protects each part.
4. Press **F12** and open the **Security** tab. It should show **Key exchange: X25519MLKEM768**.
5. Click **Log out**, then log in again.

| Page | URL |
|---|---|
| Sign up | https://localhost:7654/signup |
| Log in | https://localhost:7654/login |
| My account (needs login) | https://localhost:7654/account |
| Crypto info (JSON) | https://localhost:7654/crypto |
| API docs | https://localhost:7654/docs |

## 6. Stop and clean up

```bash
docker rm -f fastapi-pq              # stop and remove the container
docker volume rm fastapi-pq-data     # delete saved users (if you used -v)
docker rmi fastapi-pq                # remove the image
```

## Security notes

This is a teaching sample. It gets the important parts right: hashed passwords, signed `HttpOnly`/`Secure`/`SameSite=Lax` cookies, a constant-time cookie check, the same response for an unknown email and a wrong password, and a quantum-safe network connection. Before real use, also add:

- **Rate limiting** on `/login` and `/signup`, to slow down password guessing
- **CSRF tokens** on forms (SameSite=Lax is a basic defence only)
- **Email verification** and **password reset**
- **A real certificate** (for example Let's Encrypt) instead of the self-signed one
- A proper database (PostgreSQL) instead of SQLite, for more than a handful of users

## Troubleshooting

| Problem | Fix |
|---|---|
| `Conflict. The container name "/fastapi-pq" is already in use` | Run `docker rm -f fastapi-pq`, then `docker run` again. |
| `port is already allocated` | Another program uses 7654. Pick another port, e.g. 7700: `docker run -d --name fastapi-pq -e PORT=7700 -p 7700:7700 fastapi-pq`, then `./check.sh fastapi-pq 7700`. |
| `permission denied ... docker.sock` | Your user isn't in the `docker` group. Use `sudo`, or run `sudo usermod -aG docker $USER` and log in again. |
| Logged out after recreating the container | Run with `-v fastapi-pq-data:/data`, so the session secret and users are kept. |
| `check.sh` prints nothing for step 1 | The container isn't running. See `docker ps -a` and `docker logs fastapi-pq`. |

## For a real server later

- **Easiest:** use Ubuntu 26.04 LTS or Debian 13. They have OpenSSL 3.5, so the same `openssl-pq.cnf` works without Docker.
- **Behind nginx:** keep uvicorn on plain HTTP on localhost, and let an nginx built with OpenSSL 3.5 handle HTTPS with `ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;`. See [`../https/`](../https/).
- **Behind a load balancer or CDN:** HTTPS ends there, so switch on its post-quantum TLS policy. The app's own setting doesn't reach visitors.
