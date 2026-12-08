"""End-to-end test of signup, login and logout over the post-quantum HTTPS.

Runs inside the container (via check.sh), so the client also uses OpenSSL 3.5
and the connection negotiates X25519MLKEM768. Uses only the standard library.
"""
import http.cookiejar
import os
import secrets
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = f"https://localhost:{os.environ.get('PORT', '7654')}"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE  # self-signed test certificate

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(
    urllib.request.HTTPSHandler(context=ctx), urllib.request.HTTPCookieProcessor(jar))


def call(path, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    try:
        with opener.open(BASE + path, body) as r:
            return r.status, r.geturl(), r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.geturl(), e.read().decode()


email = f"test-{secrets.token_hex(4)}@example.com"
pw = "correct-horse-battery"
results = []


def check(name, ok):
    results.append(ok)
    print(f"  [{'ok' if ok else 'FAIL'}]  {name}")


s, url, body = call("/account")
check("account page without login redirects to /login", url.endswith("/login"))
s, url, body = call("/signup", {"email": email, "password": "short", "confirm": "short"})
check("signup rejects a short password", s == 400)
s, url, body = call("/signup", {"email": email, "password": pw, "confirm": pw})
check(f"signup {email} lands on /account", url.endswith("/account") and email in body)
s, url, body = call("/signup", {"email": email, "password": pw, "confirm": pw})
check("signing up the same email again is refused", s == 409)
s, url, body = call("/logout", {})
check("logout returns to /login", url.endswith("/login"))
s, url, body = call("/login", {"email": email, "password": "wrong-password-1"})
check("login with wrong password is refused", s == 401)
s, url, body = call("/login", {"email": email, "password": pw})
check("login with right password lands on /account", url.endswith("/account") and email in body)

# Tamper with the session cookie: the HMAC signature must reject it.
for c in jar:
    if c.name == "session":
        c.value = c.value[:-1] + ("A" if c.value[-1] != "A" else "B")
s, url, body = call("/account")
check("tampered session cookie is rejected", url.endswith("/login"))

sys.exit(0 if all(results) else 1)
