#!/bin/sh
cd -- "$(dirname -- "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  exec python3 app.py
fi
printf '%s\n' 'Python absent. Téléchargez le ZIP portable dans les Releases GitHub.'
