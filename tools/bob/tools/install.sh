#!/bin/sh
# Installs Bob, its agent skill and its MCP server (tools/mcp/bob-mcp.py).
#   Linux x86-64: the native binary.
#   macOS (Intel or Apple Silicon) and other Linux CPUs: the same binary, run through Docker
#   (Docker Desktop, OrbStack or Colima), because Bob's compiler only targets x86-64 Linux.
#   Windows: use tools/install.ps1 in PowerShell instead.
# Usage: curl -fsSL https://raw.githubusercontent.com/bndrwe/bob/main/tools/install.sh | sh
set -eu
BIN="${BOB_DIR:-$HOME/.local/bin}"
URL="${BOB_URL:-https://github.com/bndrwe/bob/releases/latest/download/bob-linux-x86_64}"
# Until there is a release, the binary in the repo (dist/, built from main) is used instead.
DIST="${BOB_DIST_URL:-https://raw.githubusercontent.com/bndrwe/bob/main/dist/bob-linux-x86_64}"
get() { curl -fsSL -o "$1" "$URL" 2>/dev/null || curl -fsSL -o "$1" "$DIST"; }
SKILL_URL="${BOB_SKILL_URL:-https://raw.githubusercontent.com/bndrwe/bob/main/skills/bob/SKILL.md}"
SKILL_DIR="${BOB_SKILL_DIR:-$HOME/.claude/skills/bob}"
MCP_URL="${BOB_MCP_URL:-https://raw.githubusercontent.com/bndrwe/bob/main/tools/mcp/bob-mcp.py}"
mkdir -p "$BIN" "$SKILL_DIR"
curl -fsSL -o "$SKILL_DIR/SKILL.md" "$SKILL_URL"
case "$(uname -s)-$(uname -m)" in
Linux-x86_64 | Linux-amd64)
    get "$BIN/bob"
    chmod +x "$BIN/bob"
    ;;
*)
    if ! command -v docker >/dev/null 2>&1; then
        echo "On this system Bob runs inside Docker. Install Docker Desktop, OrbStack or Colima, start it, then run this again." >&2
        exit 1
    fi
    get "$BIN/bob-linux-x86_64"
    chmod +x "$BIN/bob-linux-x86_64"
    # On ARM hosts (Apple Silicon) Docker Desktop's default Rosetta emulation computes wrong
    # results for Bob (issue 34), so run the binary through QEMU in a native image instead.
    case "$(uname -m)" in
    x86_64 | amd64)
        IMG="--platform linux/amd64 alpine:3" RUN=""
        docker pull -q --platform linux/amd64 alpine:3 >/dev/null
        ;;
    *)
        IMG="bob-qemu" RUN="qemu-x86_64 "
        printf 'FROM alpine:3\nRUN apk add --no-cache qemu-x86_64\n' | docker build -q -t bob-qemu - >/dev/null
        ;;
    esac
    cat >"$BIN/bob" <<'SHIM'
#!/bin/sh
# Runs Bob's Linux binary in a small container. Files under your home folder and the
# current folder are visible to it at the same paths. --init lets Ctrl-C stop a run.
D=$(cd "$(dirname "$0")" && pwd)
set -- -v "$HOME:$HOME" -w "$PWD" @IMG@ @RUN@/usr/local/bin/bob "$@"
case "$PWD/" in "$HOME"/*) ;; *) set -- -v "$PWD:$PWD" "$@" ;; esac
exec docker run --rm -i --init -u "$(id -u):$(id -g)" -e HOME="$HOME" \
    -v "$D/bob-linux-x86_64:/usr/local/bin/bob:ro" "$@"
SHIM
    sed -i.bak -e "s|@IMG@|$IMG|" -e "s|@RUN@|$RUN|" "$BIN/bob" && rm -f "$BIN/bob.bak"
    chmod +x "$BIN/bob"
    ;;
esac
V=$("$BIN/bob" version)
# The MCP server is optional: a failed download does not stop the install.
if curl -fsSL -o "$BIN/bob-mcp.py" "$MCP_URL"; then chmod +x "$BIN/bob-mcp.py"; else rm -f "$BIN/bob-mcp.py"; fi
case ":$PATH:" in *":$BIN:"*) ;; *) echo "Add $BIN to your PATH, e.g.: echo 'export PATH=\"$BIN:\$PATH\"' >> ~/.profile" ;; esac
echo "$V installed in $BIN, skill in $SKILL_DIR/SKILL.md. Next: bob spec"
if [ -f "$BIN/bob-mcp.py" ]; then
    PY=$(command -v python3 || echo python3)
    command -v python3 >/dev/null 2>&1 || echo "The MCP server needs Python 3; install it first."
    echo "MCP (optional): claude mcp add -s user bob -e BOB=\"$BIN/bob\" -- \"$PY\" \"$BIN/bob-mcp.py\""
    echo "  other clients: https://github.com/bndrwe/bob/blob/main/tools/mcp/README.md"
fi
