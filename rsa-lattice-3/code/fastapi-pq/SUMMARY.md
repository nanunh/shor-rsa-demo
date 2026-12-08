# Summary: FastAPI login app with post-quantum (lattice) key exchange

This is a sample FastAPI app with **signup, login, a protected account page and logout**. Its HTTPS uses the new lattice key exchange (Job 1). It has been tested and works. The machine's OpenSSL was too old, so the upgrade was done inside Docker rather than on the computer itself.

## Where lattice cryptography is used

**In the HTTPS connection, not in the Python code.** OpenSSL makes the secret key with ML-KEM-768 (lattice) plus X25519 (classic) before any FastAPI code runs. Every page, including the login form and the password inside it, travels through that protected tunnel automatically. The setting is one line in `openssl-pq.cnf`:

```
Groups = X25519MLKEM768:X25519:prime256v1
```

The Python code protects the other parts of the login system:

| Part | Protected by | Quantum-safe? |
|---|---|---|
| Password on the network | HTTPS with **X25519MLKEM768** (lattice) | Yes, for browsers that support it |
| Password in the database | **Argon2id** hash (never stored as text) | Yes |
| "Logged in" cookie | **HMAC-SHA256** signature | Yes |
| Server identity (certificate) | ECDSA P-256 | Not yet (browsers don't accept ML-DSA) |

Don't use RS256 or ES256 (RSA or ECDSA) login tokens. They bring back the RSA weakness.

## SSL versions on this machine

| Tool | Version | Needed | Supports ML-KEM? |
|---|---|---|---|
| OpenSSL | 3.0.2 | 3.5+ | No |
| Python's SSL (Python 3.10) | OpenSSL 3.0.2 | 3.5+ | No |
| OpenSSH | 8.9 | 10.0+ | No |

**An upgrade is needed.** The system is Ubuntu 22.04, and Ubuntu 24.04 also has OpenSSL 3.0. Only Ubuntu 26.04 or Debian 13 ship OpenSSL 3.5.

## How the upgrade was done

Replacing OpenSSL on the computer could break apt, ssh and many other programs. So the app runs **inside Docker**, in a container with **Debian 13, Python 3.13 and OpenSSL 3.5.10**. The computer is unchanged, and deleting the container undoes everything.

## The app

It's in `rsa-lattice-3/code/fastapi-pq/`:

| File | What it does |
|---|---|
| `app/main.py` | Signup, login, account, logout and `/crypto`. Hashes passwords with Argon2id and signs cookies with HMAC-SHA256. |
| `openssl-pq.cnf` | **The lattice setting** (Job 1) |
| `start.sh` | Makes a test certificate (classic ECDSA, for Job 2) and starts HTTPS on port **7654** |
| `Dockerfile` | Builds the container with OpenSSL 3.5 |
| `check.sh` | Shows which key exchange is actually used, then runs the login tests |
| `smoke_test.py` | Tests signup, login, logout and a tampered cookie |
| `README.md` | All the steps, security notes and troubleshooting |

## Test results

```text
1) Modern client:  Negotiated TLS1.3 group: X25519MLKEM768   ← lattice is used
2) Old client:     Peer Temp Key: X25519                     ← old clients still connect
3) /crypto:        OpenSSL 3.5.10, configured groups X25519MLKEM768, X25519, prime256v1
4) Login tests:    8 of 8 passed (signup, duplicate email, wrong password,
                   login, logout, tampered cookie rejected)
```

## Steps to run it

```bash
cd ~/Documents/github-repo/shor-rsa-demo/rsa-lattice-3/code/fastapi-pq
docker rm -f fastapi-pq 2>/dev/null          # remove any old copy (avoids "name already in use")
docker build -t fastapi-pq .
docker run -d --name fastapi-pq -p 7654:7654 -v fastapi-pq-data:/data fastapi-pq
./check.sh
```

To try it in the browser:

1. Open **https://localhost:7654** in Chrome and accept the certificate warning ("Advanced", then "Proceed").
2. Create an account, look at the **My account** page, then log out and log in again.
3. Press **F12** and open the **Security** tab. It should show **Key exchange: X25519MLKEM768**.

The API docs are at **https://localhost:7654/docs**.

To stop and remove it:

```bash
docker rm -f fastapi-pq
docker volume rm fastapi-pq-data
docker rmi fastapi-pq
```

## For a real server later

- **Easiest:** use Ubuntu 26.04 or Debian 13. They have OpenSSL 3.5, so Docker isn't needed.
- **Behind Nginx:** put an Nginx built with OpenSSL 3.5 in front of the app, using the setting in `rsa-lattice-3/code/https/`.
- **Behind a load balancer or CDN:** turn on its post-quantum setting, because that's where HTTPS happens.
- **Before real use:** add rate limiting, CSRF tokens, email verification and a real certificate (see `README.md`).
