#!/usr/bin/env bash
# Sets the place icon and/or detail-page thumbnails (previews) via Open Cloud.
# Usage: set_place_media.sh read|icon <imageId>|previews <id> [<id>...]
# Reads ROBLOX_API_KEY from .env internally and never prints it.
set -u
PLACE=112349951625680
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
KEY=$(grep -E '^\s*ROBLOX_API_KEY\s*=' "$ROOT/.env" | head -1 | sed -E 's/^\s*ROBLOX_API_KEY\s*=\s*//; s/\r$//; s/^"//; s/"$//')
U="https://apis.roblox.com/assets/v1/assets/$PLACE"
case "$1" in
  read) curl -s "$U?readMask=icon,previews" -H "x-api-key: $KEY"; echo ;;
  icon) curl -s -X PATCH "$U?updateMask=icon" -H "x-api-key: $KEY" \
          -F "request={\"assetId\":\"$PLACE\",\"icon\":\"assets/$2\"};type=application/json"; echo ;;
  previews) shift; P=""; for id in "$@"; do P="$P{\"asset\":\"assets/$id\"},"; done; P="[${P%,}]"
          curl -s -X PATCH "$U?updateMask=previews" -H "x-api-key: $KEY" \
          -F "request={\"assetId\":\"$PLACE\",\"previews\":$P};type=application/json"; echo ;;
esac
