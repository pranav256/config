#!/usr/bin/env bash

swaylock_opts=(-c 000000 -i ~/.config/walls/lock.png -s fill --font "IosevkaTerm Nerd Font Propo" --indicator-radius 84 --indicator-thickness 3 --inside-color 070405d8 --inside-clear-color 070405d8 --inside-ver-color 1f1604d8 --inside-wrong-color 1c0407d8 --ring-color 2a1a1d --ring-clear-color ff2a38 --ring-ver-color ffbe3b --ring-wrong-color ff0022 --key-hl-color ff2a38 --bs-hl-color ffbe3b --line-color 00000000 --line-clear-color 00000000 --line-ver-color 00000000 --line-wrong-color 00000000 --separator-color 00000000 --text-color f2eaea --text-clear-color ff2a38 --text-ver-color ffbe3b --text-wrong-color ff0022 --indicator-idle-visible -F)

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
