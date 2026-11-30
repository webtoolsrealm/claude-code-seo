#!/usr/bin/env bash
# Run the HTML SEO lint with whichever Python works on this machine
# (python3 on macOS/Linux, python or py on Windows).
DIR="$(cd "$(dirname "$0")" && pwd)"
for p in python3 python py; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c "import sys" >/dev/null 2>&1 </dev/null; then
    exec "$p" "$DIR/html_seo_lint.py"
  fi
done
exit 0
