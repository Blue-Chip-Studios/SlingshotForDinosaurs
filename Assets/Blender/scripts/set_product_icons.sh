#!/usr/bin/env bash
# Sets the image of selected developer products: set_product_icons.sh <productId> <iconName> [<productId> <iconName> ...]
# Icons are Assets/Exports/Icons/<iconName>.png. Reads ROBLOX_API_KEY from .env internally; never prints it.
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
KEY=$(grep -E '^\s*ROBLOX_API_KEY\s*=' "$ROOT/.env" | head -1 | sed -E 's/^\s*ROBLOX_API_KEY\s*=\s*//; s/\r$//; s/^"//; s/"$//')
U=10778444607
cd "$ROOT"
while [ $# -ge 2 ]; do
  code=$(curl -s -o /dev/null -w "%{http_code}" -X PATCH -H "x-api-key: $KEY" "https://apis.roblox.com/developer-products/v2/universes/$U/developer-products/$1" -F "imageFile=@Assets/Exports/Icons/$2.png;type=image/png")
  echo "product $1 $2 -> $code"; sleep 0.3
  shift 2
done
