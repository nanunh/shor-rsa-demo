# Shared helpers for the rsa-lattice-3 examples. Sourced by each script, not run directly.
#
# Every example works in its own temporary folder, needs no root access,
# and removes everything it created when it exits.

set -euo pipefail

CODE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

banner() {
    echo
    echo "========================================================================"
    echo "$1"
    echo "========================================================================"
}

say() { echo "  $*"; }

# Print a file's size in bytes.
size() { wc -c < "$1" | tr -d ' '; }

# Print a file as one line of lowercase hex (od is always installed; xxd often is not).
hex() { od -An -v -tx1 "$1" | tr -d ' \n'; }

# Show the first 16 hex digits of a file, then its size.
short() { echo "$(hex "$1" | cut -c1-16)...  ($(size "$1") bytes)"; }

# Change one byte of a file by flipping all its bits, so the byte is always
# different (writing a fixed letter would change nothing if it was already there).
flip_byte() {
    local f="$1" off="$2" b
    b=$(dd if="$f" bs=1 skip="$off" count=1 status=none | od -An -tu1 | tr -d ' ')
    printf "$(printf '\\x%02x' $((b ^ 0xff)))" | dd of="$f" bs=1 seek="$off" conv=notrunc status=none
}

# Make a temporary working folder and delete it (and stop any background
# servers listed in $PIDS) when the script exits.
PIDS=""
make_workdir() {
    WORK="$(mktemp -d "${TMPDIR:-/tmp}/pq-example.XXXXXX")"
    trap 'for p in $PIDS; do kill "$p" 2>/dev/null || true; done; rm -rf "$WORK"' EXIT
    cd "$WORK"
}

# Stop early, with a clear message, if the installed tools are too old.
require() { "$CODE_DIR/check-tools.sh" --quiet "$@"; }

# Wait until something is listening on a local TCP port.
wait_for_port() {
    local port="$1" i
    for i in $(seq 1 50); do
        if (exec 3<>"/dev/tcp/127.0.0.1/$port") 2>/dev/null; then return 0; fi
        sleep 0.1
    done
    echo "  Nothing started listening on port $port." >&2
    return 1
}
