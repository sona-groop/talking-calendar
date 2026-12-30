#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
# Install Talking Calendar for just you on Sona. Run: sona/install-local.sh
# It appears in the menu under Office, and a small helper rings your
# reminders once a minute while Talking Calendar is closed.
# To remove it: sona/install-local.sh remove
# Your reminders, scores and settings stay in ~/.local/share/SonaGroop/TalkingCalendar.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
UNITS=${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user
LINK=$SHARE/talking-calendar/app
if [ "${1:-}" = remove ]; then
  systemctl --user disable --now talking-calendar-reminders.timer 2>/dev/null || true
  rm -f "$UNITS/talking-calendar-reminders.service" "$UNITS/talking-calendar-reminders.timer"
  systemctl --user daemon-reload 2>/dev/null || true
  rm -f "$LINK" "$SHARE/applications/talking-calendar.desktop"
  echo "Talking Calendar removed from the menu. Your reminders are kept."
  exit 0
fi
mkdir -p "$SHARE/talking-calendar" "$SHARE/applications" "$UNITS"
echo "Building Talking Calendar..."
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/talking-calendar|" sona/talking-calendar.desktop > "$SHARE/applications/talking-calendar.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Setting up the reminder helper..."
cat > "$UNITS/talking-calendar-reminders.service" <<UNIT
[Unit]
Description=Talking Calendar reminders (rings reminders while Talking Calendar is closed)

[Service]
Type=oneshot
Environment=PATH=/run/wrappers/bin:/run/current-system/sw/bin:/etc/profiles/per-user/%u/bin:%h/.nix-profile/bin:/usr/local/bin:/usr/bin:/bin
Environment=TALKING_CALENDAR_SOUND=$LINK/share/talking-calendar/sounds/reminder.wav
ExecStart=$LINK/bin/talking-calendar-reminders
UNIT
cat > "$UNITS/talking-calendar-reminders.timer" <<UNIT
[Unit]
Description=Check Talking Calendar reminders once a minute

[Timer]
OnCalendar=*-*-* *:*:05
AccuracySec=5s
Persistent=false

[Install]
WantedBy=timers.target
UNIT
systemctl --user daemon-reload
systemctl --user enable --now talking-calendar-reminders.timer
echo "Talking Calendar installed. Find it in the menu under Office."
