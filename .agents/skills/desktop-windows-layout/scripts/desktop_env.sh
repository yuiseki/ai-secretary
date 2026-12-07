#!/usr/bin/env bash
# Print `export DISPLAY=...` and `export XAUTHORITY=...` for the live KDE/X11
# desktop. The display number changes between :0 and :1 across reboots, so
# never hard-code it. Use as:
#
#   eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
#
# 1. Read DISPLAY and XAUTHORITY from the running plasmashell (exact name match,
#    not pgrep -f, so this script cannot match itself).
# 2. Otherwise probe :0 to :3 with xdpyinfo.
# Exits 1 when no display answers. DESKTOP_ENV_NO_PROC=1 skips step 1 (tests).
set -euo pipefail

works() { DISPLAY="$1" XAUTHORITY="$2" timeout 3 xdpyinfo >/dev/null 2>&1; }

emit() { printf 'export DISPLAY=%s\nexport XAUTHORITY=%s\n' "$1" "$2"; exit 0; }

if [[ "${DESKTOP_ENV_NO_PROC:-}" != 1 ]]; then
  for pid in $(pgrep -u "$(id -u)" -x plasmashell || true); do
    env_file="/proc/$pid/environ"
    [[ -r "$env_file" ]] || continue
    d="$(tr '\0' '\n' <"$env_file" | sed -n 's/^DISPLAY=//p' | head -1)"
    a="$(tr '\0' '\n' <"$env_file" | sed -n 's/^XAUTHORITY=//p' | head -1)"
    a="${a:-$HOME/.Xauthority}"
    if [[ -n "$d" ]] && works "$d" "$a"; then emit "$d" "$a"; fi
  done
fi

for a in "$HOME/.Xauthority" "/run/user/$(id -u)/gdm/Xauthority"; do
  [[ -r "$a" ]] || continue
  for d in :0 :1 :2 :3; do
    if works "$d" "$a"; then emit "$d" "$a"; fi
  done
done

echo "desktop_env.sh: no X display answered (:0-:3); is the desktop logged in?" >&2
exit 1
