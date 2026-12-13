#!/bin/sh
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3.9+ erforderlich / Python 3.9+ required."
    read -r answer
    exit 1
fi
python3 -B app.py "$@"
result=$?
if [ "$result" -ne 0 ]; then
    echo "Zum Schließen Enter drücken / Press Enter to close."
    read -r answer
fi
exit "$result"
