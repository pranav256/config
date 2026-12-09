#!/usr/bin/env bash

set_background() {
  local wall_name=""
  if [[ -f "$HOME/.cache/wall.txt" ]]; then
    wall_name="$(<"$HOME/.cache/wall.txt")"
  fi

  pkill -x swaybg 2>/dev/null || true

  if [[ -n "$wall_name" && -f "$wall_name" ]]; then
    swaybg -i "$wall_name" -m fill > /dev/null 2>&1 &
  elif [[ -f "$HOME/.config/walls/monochrome.png" ]]; then
    swaybg -i "$HOME/.config/walls/monochrome.png" -m fill > /dev/null 2>&1 &
  else
    swaybg -i "$HOME/.config/walls/wall.png" -m fill > /dev/null 2>&1 &
  fi
  exit 0
}

set_background
