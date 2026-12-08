#!/bin/bash

. "$HOME/.cache/wal/colors.sh" # import colors from pywal

THEME_NAME="theme"

DIR=$(dirname "${BASH_SOURCE[0]}")
THEME_DIR="$DIR/$THEME_NAME"

# Converts hex colors into rgb joined with comma
# #fff -> 255, 255, 255
hexToRgb() {
    plain=${1#*#}
    printf "%d, %d, %d" "0x${plain:0:2}" "0x${plain:2:2}" "0x${plain:4:2}"
}

prepare() {
    rm -rf "$THEME_DIR"
    mkdir -p "$THEME_DIR/images"

    background_image="images/theme_ntp_background_norepeat.png"
    cp "$wallpaper" "$THEME_DIR/$background_image"
}

bg_rgb=$(hexToRgb "$background")
fg_rgb=$(hexToRgb "$foreground")
accent_rgb=$(hexToRgb "$color9")
secondary_rgb=$(hexToRgb "$color3")

generate() {
    cat > "$THEME_DIR/manifest.json" << EOF
{
  "manifest_version": 3,
  "version": "1.0",
  "name": "$THEME_NAME Theme",
  "theme": {
    "images": {
      "theme_ntp_background": "$background_image"
    },
    "colors": {
      "frame": [$bg_rgb],
      "frame_inactive": [$bg_rgb],
      "toolbar": [$accent_rgb],
      "ntp_text": [0, 0, 0],
      "ntp_link": [$accent_rgb],
      "ntp_section": [$secondary_rgb],
      "button_background": [$fg_rgb],
      "toolbar_button_icon": [$fg_rgb],
      "toolbar_text": [$fg_rgb],
      "omnibox_background": [$bg_rgb],
      "omnibox_text": [$fg_rgb]
    },
    "properties": {
      "ntp_background_alignment": "bottom"
    }
  }
}
EOF
}

prepare
generate
echo "changing brave background image"
mkdir -p "$HOME/.config/BraveSoftware/Brave-Browser/Default"
cp "$THEME_DIR/images/theme_ntp_background_norepeat.png" "$HOME/.config/BraveSoftware/Brave-Browser/Default/sanitized_background_image.png"
echo "Pywal Chrome theme generated at $THEME_DIR"
