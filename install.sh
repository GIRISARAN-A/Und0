#!/usr/bin/env bash

echo "[+] Installing undo CLI Tool"

# Make tool.py executable
chmod +x undo.py

# Detect OS: if Termux, use ~/.local/bin, else /usr/local/bin
if [ -d "$HOME/.termux" ]; then
    BIN_DIR="$HOME/.local/bin"
    mkdir -p "$BIN_DIR"
else
    BIN_DIR="/usr/local/bin"
fi

# Create symlink for easy usage
ln -sf "$(pwd)/undo.py" "$BIN_DIR/undo"

echo "[+] Installed successfully!"
echo "Usage examples:"
echo "  undo  <path>           # delete safely with backup"
echo "  undo --restore        # restore last deleted"
echo "  undo --history        # show deletion history"
echo "  undo --del <index>    # delete backup from history"
