#!/bin/sh
# Make a self-signed ECDSA certificate on first start, then serve HTTPS.
set -e
mkdir -p /certs
if [ ! -f /certs/server.key ]; then
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 365 \
    -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
    -keyout /certs/server.key -out /certs/server.crt 2>/dev/null
  echo "Created self-signed certificate in /certs"
fi
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-7654}" \
  --ssl-keyfile /certs/server.key --ssl-certfile /certs/server.crt
