#!/usr/bin/env bash

# Detect whether we're running on Xorg or Wayland
if [ "$XDG_SESSION_TYPE" = "wayland" ]; then
    lock="swaylock -i ~/.config/walls/lock.png"
    lock_bg="swaylock -f -i ~/.config/walls/lock.png"
else
    lock="i3lock -i ~/.config/walls/lock.png"
    lock_bg="i3lock -i ~/.config/walls/lock.png"
fi

suspend="$lock_bg && loginctl suspend"
hibernate="$lock_bg && loginctl hibernate"

# Session logout
if [ "$XDG_CURRENT_DESKTOP" = "i3" ]; then
    logout="i3-msg exit"
elif [ "$XDG_CURRENT_DESKTOP" = "Hyprland" ]; then
    logout="killall Hyprland"
elif [ "$XDG_CURRENT_DESKTOP" = "sway:wlroots" ] || [ -n "$SWAYSOCK" ]; then
    logout="swaymsg exit"
elif pgrep -x bspwm >/dev/null; then
    logout="bspc quit"
else
    logout="loginctl terminate-user $USER"
fi

options=(
    "LOCK"
    "SUSPEND"
    "HIBERNATE"
    "LOG-OUT"
    "RESTART"
    "POWER-OFF"
)

chosen=$(printf '%s\n' "${options[@]}" | rofi -dmenu -i -theme-str '@import "~/.config/rofi/themes/powermenu.rasi"')

case "$chosen" in
    "LOCK") eval "$lock" ;;
    "SUSPEND") eval "$suspend" ;;
    "HIBERNATE") eval "$hibernate" ;;
    "LOG-OUT") eval "$logout" ;;
    "RESTART") loginctl reboot ;;
    "POWER-OFF") loginctl poweroff ;;
    *) exit 1 ;;
esac
