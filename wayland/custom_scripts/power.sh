#!/usr/bin/env bash

swaylock_opts=(-c 000000 -i ~/.config/walls/lock.png -s fill --font "IosevkaTerm Nerd Font Propo" --indicator-radius 84 --indicator-thickness 3 --inside-color 05070ad8 --inside-clear-color 05070ad8 --inside-ver-color 05161cd8 --inside-wrong-color 1a0409d8 --ring-color 1c2633 --ring-clear-color 00e5ff --ring-ver-color 00e5ff --ring-wrong-color ff2a55 --key-hl-color 00e5ff --bs-hl-color ff2a55 --line-color 00000000 --line-clear-color 00000000 --line-ver-color 00000000 --line-wrong-color 00000000 --separator-color 00000000 --text-color e6eef7 --text-clear-color 00e5ff --text-ver-color 00e5ff --text-wrong-color ff2a55 --indicator-idle-visible -F)

run_lock() {
    if [ "$XDG_SESSION_TYPE" = "wayland" ]; then
        swaylock "${swaylock_opts[@]}"
    else
        i3lock -i ~/.config/walls/lock.png
    fi
}

run_lock_bg() {
    if [ "$XDG_SESSION_TYPE" = "wayland" ]; then
        swaylock -f "${swaylock_opts[@]}"
    else
        i3lock -i ~/.config/walls/lock.png
    fi
}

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
    "LOCK") run_lock ;;
    "SUSPEND") run_lock_bg && loginctl suspend ;;
    "HIBERNATE") run_lock_bg && loginctl hibernate ;;
    "LOG-OUT") eval "$logout" ;;
    "RESTART") loginctl reboot ;;
    "POWER-OFF") loginctl poweroff ;;
    *) exit 1 ;;
esac
