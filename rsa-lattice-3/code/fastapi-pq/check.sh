#!/bin/sh
# Prove which key exchange the running app negotiates. Uses OpenSSL 3.5
# inside the container, because the host's OpenSSL 3.0 doesn't know ML-KEM.
NAME=${1:-fastapi-pq}
PORT=${2:-7654}
echo "1) Modern client (offers hybrid lattice):"
docker exec $NAME sh -c "OPENSSL_CONF=/dev/null openssl s_client -connect localhost:$PORT -groups X25519MLKEM768:X25519 </dev/null 2>&1" | grep -E "Protocol|Negotiated|Cipher is" | sort -u
echo
echo "2) Old client (classic X25519 only), should still connect:"
docker exec $NAME sh -c "OPENSSL_CONF=/dev/null openssl s_client -connect localhost:$PORT -groups X25519 </dev/null 2>&1" | grep -E "Negotiated|Temp Key" | sort -u
echo
echo "3) The app itself:"
curl -sk https://localhost:$PORT/crypto | python3 -m json.tool
echo
echo "4) Signup, login and logout over the lattice-protected connection:"
docker exec -e PORT=$PORT $NAME python /srv/smoke_test.py
