#!/bin/sh
set -e

CDPATH= cd -- "$(dirname -- "$0")"
script=app.py
python=python3
case "${1:-}" in
    --desktop|--install-icon)
        script=desktop.py
        # The desktop's PyGObject bindings are installed for the system Python.
        if [ -x /usr/bin/python3 ]; then python=/usr/bin/python3; fi
        ;;
esac
if ! "$python" -B -c 'import sqlite3, sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
    printf '%s\n' 'Python 3.9 oder neuer mit SQLite erforderlich.' 'Python 3.9 or later with SQLite support is required.' >&2
    exit 1
fi

exec "$python" -B "$script" "$@"
