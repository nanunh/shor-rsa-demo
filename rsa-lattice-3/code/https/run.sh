#!/usr/bin/env bash
# Post-quantum HTTPS: see it work, switch it on in nginx, check real websites.
#
#     ./run.sh             # all three parts
#     ./run.sh --offline   # skip part 3, which connects to public websites
#
# Runs as an ordinary user on high local ports (8443 and 9443); needs no root.

source "$(dirname "$0")/../lib.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"
OFFLINE=0; [ "${1:-}" = "--offline" ] && OFFLINE=1
require openssl nginx curl
make_workdir

# What group did a TLS 1.3 connection use? (s_client reports classical ones on a "Temp Key" line.)
negotiated() {
    local out g; out="$(echo | openssl s_client -connect "127.0.0.1:$1" "${@:2}" 2>&1)" || true
    g="$(sed -nE 's/^Negotiated TLS1\.3 group: (.+)$/\1/p' <<<"$out" | head -n1)"
    [ -z "$g" ] || [ "$g" = "<NULL>" ] && g="$(sed -nE 's/^(Peer|Server) Temp Key: ([^,]+).*/\2/p' <<<"$out" | head -n1)"
    if [ -n "$g" ]; then echo "$g"
    elif grep -q "alert handshake failure" <<<"$out"; then echo "REFUSED (no group in common)"
    else echo "no connection"; fi
}

# The server's certificate is an ordinary classical (ECDSA P-256) one: post-quantum
# key exchange protects the session keys and does not need a new certificate.
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 7 \
    -keyout server.key -out server.pem -subj "/CN=localhost" 2>/dev/null

banner "1. See it work: an OpenSSL test server that accepts only X25519MLKEM768"
openssl s_server -accept 8443 -cert server.pem -key server.key -groups X25519MLKEM768 -www -quiet &
PIDS="$PIDS $!"; wait_for_port 8443
say "openssl s_server -accept 8443 -cert server.pem -key server.key -groups X25519MLKEM768 -www"
say ""
say "A current client (offers X25519MLKEM768):  $(negotiated 8443 -groups X25519MLKEM768:X25519)"
say "An old client (offers only X25519):        $(negotiated 8443 -groups X25519)"
say "The session key now comes from ML-KEM-768 and X25519 together, so an"
say "attacker would need to break both to read traffic recorded today."

banner "2. Switch it on in nginx (the same line you would add on a real server)"
mkdir -p ng/logs ng/tmp
cat > ng/nginx.conf <<EOF
pid $WORK/ng/nginx.pid;
error_log $WORK/ng/logs/error.log;
events {}
http {
    access_log $WORK/ng/logs/access.log;
    client_body_temp_path $WORK/ng/tmp; proxy_temp_path $WORK/ng/tmp;
    fastcgi_temp_path $WORK/ng/tmp; uwsgi_temp_path $WORK/ng/tmp; scgi_temp_path $WORK/ng/tmp;
    server {
        listen 127.0.0.1:9443 ssl;
        ssl_certificate     $WORK/server.pem;
        ssl_certificate_key $WORK/server.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
        location / { return 200 "Hello over post-quantum HTTPS\n"; }
    }
}
EOF
nginx -p "$WORK/ng" -c "$WORK/ng/nginx.conf" -e "$WORK/ng/logs/error.log"
PIDS="$PIDS $(cat ng/nginx.pid)"; wait_for_port 9443
say "In the server block:  ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;"
say "(the full example is in nginx-pq.conf)"
say ""
say "curl fetches the page:  $(curl -sk https://127.0.0.1:9443/)"
say "curl reports:           $(curl -skv https://127.0.0.1:9443/ 2>&1 | sed -nE 's/^\* SSL connection using (.*)/\1/p')"
say "A current client:       $(negotiated 9443)"
say "An old client:          $(negotiated 9443 -groups X25519)   <- still served, classical fallback"
nginx -p "$WORK/ng" -c "$WORK/ng/nginx.conf" -e "$WORK/ng/logs/error.log" -s stop 2>/dev/null || true

banner "3. Check real websites (check-site.sh works on any host)"
if [ $OFFLINE -eq 1 ]; then
    say "Skipped (--offline)."
else
    say "./check-site.sh www.google.com www.cloudflare.com github.com"
    say ""
    "$HERE/check-site.sh" www.google.com www.cloudflare.com github.com | sed 's/^/  /' || true
    say ""
    say "Results change as sites upgrade; run it on your own sites and on the"
    say "services you depend on."
fi
