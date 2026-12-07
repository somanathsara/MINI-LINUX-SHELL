#!/usr/bin/env bash
# macOS launcher: double-click this file in Finder (opens Terminal)
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
    python3 shell.py
else
    python shell.py
fi
