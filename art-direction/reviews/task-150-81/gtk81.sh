set -eu
export DISPLAY=:102
export ASTRAL_WEBKIT_GTK="$HOME/.cache/ms-playwright/webkit-2336/minibrowser-gtk"
export ASTRAL_WEBKIT_EXECUTABLE=/workspace/astral52/flow/webkit-gtk.sh
export ASTRAL_WEBKIT_EXTRA="/workspace/scratch/task-150-04/apt/root/usr/lib/x86_64-linux-gnu:/workspace/astral52/gtk-extra/usr/lib/x86_64-linux-gnu"
/workspace/astral52/gtk-extra/usr/bin/Xvfb :102 -screen 0 1280x1024x24 -nolisten tcp -noreset > logs/xvfb.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in {1..20}; do test -S /tmp/.X11-unix/X102 && break; sleep .2; done
python -B browser81.py gtk > logs/browser-gtk.log 2>&1
