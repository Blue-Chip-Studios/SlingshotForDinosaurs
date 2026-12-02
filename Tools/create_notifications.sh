#!/usr/bin/env bash
# Creates the scheduled notification messages (Config/NotificationConfig.luau) through Open Cloud
# and prints their ids. Needs the API key in .env to have the permission
# universe.notification-string:write ("Notifications" > write, in the API key's access settings).
# Reads ROBLOX_API_KEY from .env internally; never prints it.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KEY=$(grep -E '^\s*ROBLOX_API_KEY\s*=' "$ROOT/.env" | head -1 | sed -E 's/^\s*ROBLOX_API_KEY\s*=\s*//; s/\r$//; s/^"//; s/"$//')
U=10778444607
create() {
  curl -s -X POST -H "x-api-key: $KEY" -H "Content-Type: application/json" \
    "https://apis.roblox.com/notifications/v1/developer-configuration/create-notification" \
    -d "{\"name\":\"$1\",\"content\":\"$2\",\"universeId\":$U}"
  echo "  <- $1"
  sleep 0.5
}
create "DailyReady" "🎁 Your Day {day} reward is ready: {reward}! Keep your streak going."
create "ParkFull" "🦖 Your dino park is full of cash! Come collect it."
create "NewExclusive" "✨ A new limited dino just arrived: {dino}! Only here for a short time."
echo "Paste each id into Config/NotificationConfig.luau (Messages.<name>.MessageId)."
