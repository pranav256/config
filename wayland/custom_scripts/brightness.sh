#!/usr/bin/env bash
set -euo pipefail

# Adjust backlight brightness via systemd-logind so it works without root or video group.
direction="${1:-}"
step_pct="${2:-5}"

dev_dir=$(find /sys/class/backlight -mindepth 1 -maxdepth 1 | head -n 1)
if [ -z "$dev_dir" ]; then
  echo "No backlight device found under /sys/class/backlight" >&2
  exit 1
fi

dev_name=$(basename "$dev_dir")
cur=$(cat "$dev_dir/brightness")
max=$(cat "$dev_dir/max_brightness")
step=$(( (max * step_pct + 50) / 100 ))
[ "$step" -lt 1 ] && step=1

case "$direction" in
  up)
    target=$(( cur + step ))
    [ "$target" -gt "$max" ] && target="$max"
    ;;
  down)
    target=$(( cur - step ))
    [ "$target" -lt 1 ] && target=1
    ;;
  *)
    echo "Usage: $0 {up|down} [percent]" >&2
    exit 2
    ;;
esac

busctl call org.freedesktop.login1 /org/freedesktop/login1/session/auto \
  org.freedesktop.login1.Session SetBrightness ssu backlight "$dev_name" "$target"
