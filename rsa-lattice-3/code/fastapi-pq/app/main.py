"""Sample FastAPI app with signup and login, served over post-quantum HTTPS.

Where each protection comes from:

  Network (Job 1)      Hybrid X25519MLKEM768 key exchange (lattice ML-KEM-768 +
                       classic X25519). Done by OpenSSL 3.5, configured in
                       openssl-pq.cnf. There is no lattice code in this file:
                       every request below has already passed through the
                       lattice-protected tunnel before it reaches Python.
  Certificate (Job 2)  Classic ECDSA P-256, until browsers accept ML-DSA.
  Stored passwords     Argon2id hashes, never the password itself.
  "Logged in" cookie   Signed with HMAC-SHA256 using a server secret.
                       Not RSA/ECDSA-signed tokens (RS256/ES256), which a
                       quantum computer could forge.

Hashing and HMAC are not broken by Shor's algorithm, so the whole chain is
quantum-safe apart from the certificate, which only has to resist forgery
at the moment it is checked.
"""
import base64
import hashlib
import hmac
import html
import os
import re
import secrets
import sqlite3
import ssl
import time
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

DATA_DIR = Path(os.environ.get("DATA_DIR", "/data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "app.db"
SECRET_PATH = DATA_DIR / "session-secret.key"
COOKIE = "session"
SESSION_SECONDS = 8 * 3600
MIN_PASSWORD = 10
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

hasher = PasswordHasher()  # Argon2id with the library's recommended settings
DUMMY_HASH = hasher.hash(secrets.token_hex(16))  # used to keep timing even for unknown emails

app = FastAPI(title="Post-quantum FastAPI sample")


# ---------- storage ----------

def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


with db() as conn:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        " id INTEGER PRIMARY KEY,"
        " email TEXT UNIQUE NOT NULL,"
        " password_hash TEXT NOT NULL,"
        " created_at INTEGER NOT NULL)"
    )


def load_secret() -> bytes:
    """32 random bytes for HMAC, created once and kept in the data folder."""
    if not SECRET_PATH.exists():
        SECRET_PATH.write_bytes(secrets.token_bytes(32))
        SECRET_PATH.chmod(0o600)
    return SECRET_PATH.read_bytes()


SECRET = load_secret()


# ---------- session cookie: HMAC-SHA256, quantum-safe ----------

def _sign(payload: str) -> str:
    mac = hmac.new(SECRET, payload.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode().rstrip("=")


def make_session(user_id: int) -> str:
    payload = f"{user_id}.{int(time.time()) + SESSION_SECONDS}"
    return f"{payload}.{_sign(payload)}"


def read_session(value: str | None) -> int | None:
    """Return the user id if the cookie is untampered and not expired."""
    if not value or value.count(".") != 2:
        return None
    user_id, expires, sig = value.split(".")
    if not hmac.compare_digest(sig, _sign(f"{user_id}.{expires}")):
        return None
    if not (user_id.isdigit() and expires.isdigit()) or int(expires) < time.time():
        return None
    return int(user_id)


def current_user(request: Request) -> sqlite3.Row | None:
    uid = read_session(request.cookies.get(COOKIE))
    if uid is None:
        return None
    with db() as conn:
        return conn.execute("SELECT id, email, created_at FROM users WHERE id = ?", (uid,)).fetchone()


def logged_in_redirect(user_id: int) -> RedirectResponse:
    resp = RedirectResponse("/account", status_code=303)
    # HttpOnly: page scripts can't read it. Secure: only sent over HTTPS.
    # SameSite=Lax: not sent on cross-site form posts (basic CSRF protection).
    resp.set_cookie(COOKIE, make_session(user_id), max_age=SESSION_SECONDS,
                    httponly=True, secure=True, samesite="lax")
    return resp


# ---------- pages ----------

CSS = """
body{margin:0;font:16px/1.5 system-ui,sans-serif;background:#f4f6f8;color:#121212}
main{max-width:440px;margin:48px auto;padding:0 16px}
.card{background:#fff;border:1px solid #d5dde2;padding:28px}
h1{font-size:26px;margin:0 0 18px}
label{display:block;font-weight:600;margin:14px 0 4px}
input{width:100%;box-sizing:border-box;font:16px system-ui;padding:10px;border:1px solid #8a959e}
button{margin-top:20px;width:100%;padding:12px;font:600 16px system-ui;border:0;background:#2e6f8e;color:#fff;cursor:pointer}
.err{background:#fde8e7;color:#a50e08;padding:10px;margin-bottom:8px}
.alt{margin-top:16px;font-size:15px}
.lock{font-size:14px;color:#2e6f8e;margin-top:18px;border-top:1px solid #d5dde2;padding-top:12px}
table{border-collapse:collapse;width:100%;font-size:14px;margin-top:12px}
td,th{text-align:left;border-bottom:1px solid #d5dde2;padding:6px 4px;vertical-align:top}
"""

LOCK_NOTE = ('<p class="lock">This server offers the hybrid <b>X25519MLKEM768</b> key '
             'exchange (lattice ML-KEM-768 + X25519). Current Chrome, Edge and Firefox use it; '
             'older browsers fall back to X25519. To check yours: F12, then the Security tab.</p>')


def page(title: str, body: str, status: int = 200) -> HTMLResponse:
    return HTMLResponse(
        f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head>"
        f"<body><main><div class='card'>{body}</div></main></body></html>",
        status_code=status,
    )


def form_page(kind: str, error: str = "", email: str = "", status: int = 200) -> HTMLResponse:
    signup = kind == "signup"
    title = "Create an account" if signup else "Log in"
    err = f"<div class='err'>{html.escape(error)}</div>" if error else ""
    confirm = ("<label for='confirm'>Confirm password</label>"
               "<input id='confirm' name='confirm' type='password' required "
               "autocomplete='new-password'>") if signup else ""
    hint = f" (at least {MIN_PASSWORD} characters)" if signup else ""
    alt = ("Already have an account? <a href='/login'>Log in</a>" if signup
           else "New here? <a href='/signup'>Create an account</a>")
    return page(title, f"""
      <h1>{title}</h1>{err}
      <form method="post" action="/{kind}">
        <label for="email">Email</label>
        <input id="email" name="email" type="email" required autocomplete="email" value="{html.escape(email)}">
        <label for="password">Password{hint}</label>
        <input id="password" name="password" type="password" required
               autocomplete="{'new-password' if signup else 'current-password'}">
        {confirm}
        <button type="submit">{title}</button>
      </form>
      <p class="alt">{alt}</p>{LOCK_NOTE}""", status)


@app.get("/", include_in_schema=False)
def home(request: Request):
    return RedirectResponse("/account" if current_user(request) else "/login", status_code=303)


@app.get("/signup", response_class=HTMLResponse)
def signup_form():
    return form_page("signup")


@app.post("/signup", response_class=HTMLResponse)
def signup(email: str = Form(...), password: str = Form(...), confirm: str = Form(...)):
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        return form_page("signup", "Please enter a valid email address.", email, 400)
    if len(password) < MIN_PASSWORD:
        return form_page("signup", f"Password must be at least {MIN_PASSWORD} characters.", email, 400)
    if password != confirm:
        return form_page("signup", "The two passwords don't match.", email, 400)
    try:
        with db() as conn:
            cur = conn.execute(
                "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
                (email, hasher.hash(password), int(time.time())))
    except sqlite3.IntegrityError:
        return form_page("signup", "An account with that email already exists.", email, 409)
    return logged_in_redirect(cur.lastrowid)


@app.get("/login", response_class=HTMLResponse)
def login_form():
    return form_page("login")


@app.post("/login", response_class=HTMLResponse)
def login(email: str = Form(...), password: str = Form(...)):
    email = email.strip().lower()
    with db() as conn:
        row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    try:
        # Verify against a dummy hash for unknown emails, so the response time
        # doesn't reveal which emails have accounts.
        hasher.verify(row["password_hash"] if row else DUMMY_HASH, password)
    except (VerifyMismatchError, InvalidHashError):
        row = None
    if row is None:
        return form_page("login", "Wrong email or password.", email, 401)
    if hasher.check_needs_rehash(row["password_hash"]):
        with db() as conn:
            conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hasher.hash(password), row["id"]))
    return logged_in_redirect(row["id"])


@app.get("/account", response_class=HTMLResponse)
def account(request: Request):
    user = current_user(request)
    if user is None:
        return RedirectResponse("/login", status_code=303)
    since = time.strftime("%d %b %Y", time.gmtime(user["created_at"]))
    return page("My account", f"""
      <h1>My account</h1>
      <p>Logged in as <b>{html.escape(user['email'])}</b> (member since {since}).</p>
      <table>
        <tr><th>What</th><th>Protected by</th><th>Quantum-safe?</th></tr>
        <tr><td>Your password on the network</td><td>HTTPS key exchange X25519MLKEM768 (lattice)</td><td>Yes, if your browser supports it</td></tr>
        <tr><td>Your password in our database</td><td>Argon2id hash, never stored as text</td><td>Yes</td></tr>
        <tr><td>Your "logged in" cookie</td><td>HMAC-SHA256 signature</td><td>Yes</td></tr>
        <tr><td>Our server's identity</td><td>ECDSA P-256 certificate</td><td>Not yet (no ML-DSA in browsers)</td></tr>
      </table>
      <form method="post" action="/logout"><button type="submit">Log out</button></form>
      {LOCK_NOTE}""")


@app.post("/logout")
def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie(COOKIE, httponly=True, secure=True, samesite="lax")
    return resp


@app.get("/crypto")
def crypto_info():
    """Report only what this server can actually see.

    Python's ssl module doesn't expose which key-exchange group a connection
    negotiated, so this shows the configured groups instead. To see what a
    real connection used, run check.sh or look in Chrome's Security tab.
    """
    groups = None
    conf = os.environ.get("OPENSSL_CONF")
    if conf and Path(conf).exists():
        m = re.search(r"^\s*Groups\s*=\s*(\S+)", Path(conf).read_text(), re.MULTILINE)
        groups = m.group(1).split(":") if m else None
    return {
        "openssl_version": ssl.OPENSSL_VERSION,
        "openssl_has_ml_kem": ssl.OPENSSL_VERSION_INFO >= (3, 5),
        "configured_key_exchange_groups": groups,
        "note": "Configured order, most preferred first. Python can't see the group a "
                "connection negotiated; run check.sh or use Chrome's Security tab.",
        "password_storage": "argon2id",
        "session_cookie_signature": "HMAC-SHA256",
    }
