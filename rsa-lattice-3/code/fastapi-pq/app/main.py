"""Sample FastAPI app served over post-quantum HTTPS.

Job 1 (agreeing on the secret key) uses the hybrid X25519MLKEM768 key
exchange: classic X25519 and lattice ML-KEM-768 together. That is set in
openssl-pq.cnf, not here, so the application code needs no changes.

Job 2 (proving identity) still uses a classic ECDSA P-256 certificate,
because browsers don't accept ML-DSA certificates yet.
"""
import ssl

from fastapi import FastAPI

app = FastAPI(title="Post-quantum FastAPI sample")


@app.get("/")
def home():
    return {"message": "Hello over post-quantum HTTPS"}


@app.get("/crypto")
def crypto_info():
    return {
        "openssl": ssl.OPENSSL_VERSION,
        "job_1_key_exchange": "X25519MLKEM768 (hybrid: X25519 + ML-KEM-768), fallback X25519 / P-256",
        "job_2_certificate": "ECDSA P-256 (classic, until browsers accept ML-DSA)",
        "data_encryption": "AES-256-GCM / ChaCha20-Poly1305 (TLS 1.3)",
    }
