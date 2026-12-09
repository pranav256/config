#!/usr/bin/env bash

THEMES_DIR="$HOME/.config/wayland_themes"
[ -d "$THEMES_DIR" ] || THEMES_DIR="/pranav/config/wayland/themes"

if [ ! -d "$THEMES_DIR" ]; then
    notify-send "Theme Switcher" "No themes directory found"
    exit 1
fi

current_theme="monochrome"
[ -f "$HOME/.cache/current_theme.txt" ] && current_theme="$(<"$HOME/.cache/current_theme.txt")"

mapfile -t themes < <(find "$THEMES_DIR" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort)
chosen=$(printf '%s\n' "${themes[@]}" | rofi -dmenu -i -p "Theme (current: $current_theme)")
[ -z "$chosen" ] && exit 0

THEME_PATH="$THEMES_DIR/$chosen"
[ -d "$THEME_PATH" ] || exit 1

BACKUP_DIR=$(mktemp -d)
trap 'rm -rf "$BACKUP_DIR"' EXIT

backup_files=(
    "sway/variables.conf"
    "sway/lookAndFeel.conf"
    "waybar/config.jsonc"
    "waybar/style.css"
    "foot/foot.ini"
    "mako/config"
    "wofi/style.css"
    "rofi/themes/grimm.rasi"
    "gtk-3.0/gtk.css"
    "gtk-3.0/settings.ini"
    "gtk-4.0/gtk.css"
    "gtk-4.0/settings.ini"
    "qt6ct/qt6ct.conf"
    "qt6ct/colors/theme.conf"
    "btop/btop.conf"
    "btop/themes/custom.theme"
)

for rel in "${backup_files[@]}"; do
    if [ -f "$HOME/.config/$rel" ]; then
        mkdir -p "$BACKUP_DIR/$(dirname "$rel")"
        cp "$HOME/.config/$rel" "$BACKUP_DIR/$rel"
    fi
done
[ -f "$HOME/.cache/wall.txt" ] && cp "$HOME/.cache/wall.txt" "$BACKUP_DIR/wall.txt"

apply_live() {
    if [ -f "$HOME/.config/qt6ct/qt6ct.conf" ]; then
        sed -i "s|^color_scheme_path=.*|color_scheme_path=$HOME/.config/qt6ct/colors/theme.conf|" "$HOME/.config/qt6ct/qt6ct.conf"
    fi
    gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark' >/dev/null 2>&1 || true
    swaymsg reload >/dev/null 2>&1 || true
    pkill -x waybar 2>/dev/null || true
    swaymsg "exec waybar" >/dev/null 2>&1 || true
    makoctl reload >/dev/null 2>&1 || true
    [ -x "$HOME/.config/custom_scripts/setBackground.sh" ] && "$HOME/.config/custom_scripts/setBackground.sh" >/dev/null 2>&1 || true
}

cp -r "$THEME_PATH"/* "$HOME/.config/"
mkdir -p "$HOME/.cache"
if [ -f "$HOME/.config/walls/$chosen.png" ]; then
    printf '%s' "$HOME/.config/walls/$chosen.png" > "$HOME/.cache/wall.txt"
fi

apply_live

decision=$(printf "Accept\nReject (Revert)\n" | rofi -dmenu -i -p "Keep '$chosen'?")
if [ "$decision" = "Accept" ]; then
    printf '%s' "$chosen" > "$HOME/.cache/current_theme.txt"
    notify-send "Theme Switcher" "Applied theme: $chosen (restart foot/apps to refresh)"
else
    for rel in "${backup_files[@]}"; do
        if [ -f "$BACKUP_DIR/$rel" ]; then
            mkdir -p "$HOME/.config/$(dirname "$rel")"
            cp "$BACKUP_DIR/$rel" "$HOME/.config/$rel"
        fi
    done
    [ -f "$BACKUP_DIR/wall.txt" ] && cp "$BACKUP_DIR/wall.txt" "$HOME/.cache/wall.txt"
    apply_live
    notify-send "Theme Switcher" "Reverted to: $current_theme"
fi
