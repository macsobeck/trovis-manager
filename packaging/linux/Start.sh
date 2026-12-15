#!/bin/sh
set -e

CDPATH= cd -- "$(dirname -- "$0")"
if ! python3 -B -c 'import sqlite3, sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
    printf '%s\n' 'Python 3.9 oder neuer mit SQLite erforderlich.' 'Python 3.9 or later with SQLite support is required.' >&2
    exit 1
fi

exec python3 -B app.py "$@"
