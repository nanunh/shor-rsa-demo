#!/usr/bin/env bash
# Post-quantum SSH: run a private sshd that accepts only the hybrid ML-KEM key
# exchange, prove the connection uses it, and check a real server.
#
#     ./run.sh             # all three parts
#     ./run.sh --offline   # skip part 3, which connects to a public server
#
# Runs as an ordinary user on 127.0.0.1:2222 with its own keys and config;
# it does not touch the system's SSH service or your ~/.ssh folder.

source "$(dirname "$0")/../lib.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"
OFFLINE=0; [ "${1:-}" = "--offline" ] && OFFLINE=1
require ssh sshd
make_workdir
SSHD="$(command -v sshd || echo /usr/sbin/sshd)"

banner "1. Start a private SSH server that accepts only mlkem768x25519-sha256"
ssh-keygen -q -t ed25519 -N "" -f host_key
ssh-keygen -q -t ed25519 -N "" -f user_key
cp user_key.pub authorized_keys
# sshd needs absolute paths: it changes to / before starting each session.
cat > sshd_config <<EOF
ListenAddress 127.0.0.1
Port 2222
HostKey $WORK/host_key
AuthorizedKeysFile $WORK/authorized_keys
PidFile $WORK/sshd.pid
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
StrictModes no
KexAlgorithms mlkem768x25519-sha256
EOF
"$SSHD" -f "$WORK/sshd_config" -E "$WORK/sshd.log"
wait_for_port 2222; PIDS="$PIDS $(cat sshd.pid)"
say "sshd_config:  KexAlgorithms mlkem768x25519-sha256"
say "(for a real server, see sshd-pq.conf: hybrid first, classical fallback)"

SSH_OPTS=(-p 2222 -i "$WORK/user_key" -o IdentitiesOnly=yes -o BatchMode=yes
          -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR)

banner "2. Connect, and prove which key exchange was used"
out="$(ssh -v "${SSH_OPTS[@]}" "$(id -un)@127.0.0.1" 'echo "logged in as $(whoami)"' 2>&1)"
say "ssh -v -p 2222 $(id -un)@127.0.0.1 ..."
say ""
say "From ssh -v:  $(grep -o 'kex: algorithm: .*' <<<"$out" | head -n1)"
say "Command ran:  $(grep '^logged in as' <<<"$out")"
grep -q 'kex: algorithm: mlkem768x25519-sha256' <<<"$out" || { say "Expected mlkem768x25519-sha256"; exit 1; }
old="$(ssh -o LogLevel=INFO -o KexAlgorithms=curve25519-sha256 "${SSH_OPTS[@]}" "$(id -un)@127.0.0.1" true 2>&1 || true)"
grep -q 'no matching key exchange method found' <<<"$old" || { say "Expected the classical client to be refused: $old"; exit 1; }
say "A client offering only classical curve25519-sha256:"
say "  refused: no matching key exchange method found"
say "Everything typed in the session is protected by a key from ML-KEM-768 and"
say "X25519 together, so recording it now and decrypting it later fails."

banner "3. Check a real server (check-server.sh works on any host)"
if [ $OFFLINE -eq 1 ]; then
    say "Skipped (--offline)."
else
    say "./check-server.sh github.com"
    say "  $("$HERE/check-server.sh" github.com || true)"
    say "It stops before logging in, so it needs no account on the server."
fi
