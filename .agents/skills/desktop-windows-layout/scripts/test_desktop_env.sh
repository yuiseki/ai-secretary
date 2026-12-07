#!/usr/bin/env bash
# Tests for desktop_env.sh. Needs a logged-in X11 desktop on this machine.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
fail=0

check() { # name, command...
  local name="$1"; shift
  if "$@"; then echo "ok   $name"; else echo "FAIL $name"; fail=1; fi
}

out="$("$here/desktop_env.sh")"
check "prints export DISPLAY" grep -qE '^export DISPLAY=:[0-9]+$' <<<"$out"
check "prints export XAUTHORITY" grep -qE '^export XAUTHORITY=/' <<<"$out"
check "eval gives a usable display" bash -c "eval \"\$1\"; xdpyinfo >/dev/null 2>&1" _ "$out"

# Without the plasmashell lookup it must still find the display by probing.
out2="$(DESKTOP_ENV_NO_PROC=1 "$here/desktop_env.sh")"
check "probe fallback finds the same display" \
  test "$(grep DISPLAY <<<"$out2")" = "$(grep DISPLAY <<<"$out")"

# An inherited, wrong DISPLAY must not win over the live one.
out3="$(DISPLAY=:9 "$here/desktop_env.sh")"
check "ignores a stale inherited DISPLAY" \
  test "$(grep DISPLAY <<<"$out3")" = "$(grep DISPLAY <<<"$out")"

exit "$fail"
