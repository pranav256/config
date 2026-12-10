#!/usr/bin/env bash

TEMP=$(sensors | grep -m 1 'Package id 0' | awk '{print $4}' | tr -d '+°C')

if [[ -z "$TEMP" ]]; then
  TEMP=$(sensors | grep -m 1 'edge' | awk '{print $2}' | tr -d '+°C')
fi

if [[ -z "$TEMP" ]]; then
  printf '{"text":"N/A","class":"unknown"}\n'
  exit 0
fi

TEMP_INT=$(printf "%.0f" "$TEMP")

if (( TEMP_INT >= 70 )); then
  printf '{"text":"%s°C","class":"critical"}\n' "$TEMP_INT"
else
  printf '{"text":"%s°C","class":"normal"}\n' "$TEMP_INT"
fi
