#!/bin/sh
set -eu
: "${ASTRAL_WEBKIT_GTK:?point to Playwright minibrowser-gtk}"
: "${ASTRAL_WEBKIT_EXTRA:?point to user-local system dependencies}"
export WEBKIT_EXEC_PATH="$ASTRAL_WEBKIT_GTK/bin"
export WEBKIT_INJECTED_BUNDLE_PATH="$ASTRAL_WEBKIT_GTK/lib"
export LD_LIBRARY_PATH="$ASTRAL_WEBKIT_GTK/lib:$ASTRAL_WEBKIT_GTK/sys/lib:$ASTRAL_WEBKIT_EXTRA"
exec "$ASTRAL_WEBKIT_GTK/bin/MiniBrowser" "$@"
