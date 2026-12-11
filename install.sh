#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
mkdir -p "$BIN_DIR"
cat > "$BIN_DIR/grokbot-everything" <<WRAP
#!/usr/bin/env bash
exec python3 "$ROOT/grokbot_everything/cli.py" "\$@"
WRAP
chmod +x "$BIN_DIR/grokbot-everything"
printf '\n✓ installed grokbot-everything (zero dependencies)\n'
printf '  binary: %s/grokbot-everything\n' "$BIN_DIR"
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
  printf '  note: add %s to your PATH\n' "$BIN_DIR"
fi
printf '  try: %s/grokbot-everything doctor\n\n' "$BIN_DIR"
