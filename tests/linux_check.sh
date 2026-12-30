#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
# Plays Talking Calendar in a private test setup: its own runtime folder, home,
# D-Bus session, hidden display (Xvfb :87), silent sound server and a
# stand-in for Linda. Nothing reaches your screen, speakers or the screen
# reader you are using.
# It signs in someone new, rings a reminder, reads this week, walks the
# calendar, adds events to a day and lists them, adds and finds a reminder, merges a calendar file and a Google
# Calendar address, saves reminders for Google, and saves pictures in
# tests/shots/.
# Run: nix-shell -p 'python3.withPackages(p:[p.pygobject3])' dbus xvfb pulseaudio xdotool xclip imagemagick --run tests/linux_check.sh
# It tests result/bin/talking-calendar, so run nix-build first.
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
APP=${APP:-$HERE/result/bin/talking-calendar}
if [ -z "${TC_PRIVATE:-}" ]; then
  T=$(mktemp -d /tmp/tctest.XXXX); mkdir -p "$T/run" "$T/home"; chmod 700 "$T/run"
  unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  TC_PRIVATE=1 XDG_RUNTIME_DIR="$T/run" HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" XDG_DATA_HOME="$T/home/.local/share" \
    APP="$APP" T="$T" HERE="$HERE" dbus-run-session -- "$0"; rc=$?
  rm -rf "$T"; exit $rc
fi
case "$XDG_RUNTIME_DIR" in /tmp/tctest.*) ;; *) echo "Not in the private setup, stopping."; exit 1;; esac
SHOTS=$HERE/tests/shots; mkdir -p "$SHOTS"
LOG=$T/spoken.txt; : > "$LOG"
printf 'pcm.!default { type null }\n' > "$T/asound.conf"; export ALSA_CONFIG_PATH=$T/asound.conf
G=""; FL=""; SPD=""; XVFB=""; PA=""
# Stops only the process numbers this test started, even if it ends early.
cleanup() { kill $G $FL $SPD $XVFB $PA ${CLIP:-} 2>/dev/null; sleep 1; kill -9 $G 2>/dev/null; }
trap cleanup EXIT
pulseaudio -n --daemonize=no --exit-idle-time=-1 -L module-null-sink -L module-native-protocol-unix >/dev/null 2>&1 & PA=$!
python3 "$HERE/tests/fake_linda.py" "$LOG" & FL=$!
Xvfb :87 -screen 0 1280x1000x24 -nolisten tcp >/dev/null 2>&1 & XVFB=$!
mkdir -p "$T/bin"
for b in speech-dispatcher spd-say; do printf '#!/bin/sh\nexit 0\n' > "$T/bin/$b"; chmod +x "$T/bin/$b"; done
python3 "$HERE/tests/fake_speechd.py" "$T/run/speechd.sock" "$LOG" & SPD=$!
export PATH="$T/bin:$PATH" SPEECHD_ADDRESS="unix_socket:$T/run/speechd.sock"
[ "$(command -v speech-dispatcher)" = "$T/bin/speech-dispatcher" ] || { echo "Stand-in not found first, stopping."; exit 1; }
# A reminder that is due right now, saved before sign in: the first player
# gets it, and it rings.
D=$XDG_DATA_HOME/SonaGroop/TalkingCalendar; mkdir -p "$D"
printf '1\t%s\t%s\tonce\t0\t0\t0\tTest bell\n' "$(date +%F)" "$(date +%H:%M)" > "$D/reminders.txt"
# A calendar file in Downloads, as Google Calendar's Export gives.
mkdir -p "$HOME/Downloads" "$HOME/Desktop"
printf 'BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:a@google.com\r\nDTSTART:%sT180000\r\nSUMMARY:Choir practice\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' "$(date -d tomorrow +%Y%m%d)" > "$HOME/Downloads/calendar.ics"
sleep 2
export DISPLAY=:87
# A public Google calendar address on the clipboard (the US holidays one).
echo -n "https://calendar.google.com/calendar/ical/en.usa%23holiday%40group.v.calendar.google.com/public/basic.ics" | xclip -quiet -selection clipboard & CLIP=$!
k() { for key in "$@"; do xdotool key "$key"; sleep 0.5; done; }
"$APP" >"$T/app.log" 2>&1 & G=$!
sleep 5
import -window root "$SHOTS/0-welcome.png"
k Return; sleep 1.5                                  # Add my name
xdotool type --delay 80 "Tester"; sleep 0.5; k Return; sleep 1.5
k Return; sleep 2.5                                  # No PIN
import -window root "$SHOTS/1-reminder.png"
k Return; sleep 1.5                                  # Got it
import -window root "$SHOTS/2-main.png"
k Down Return; sleep 1.5                             # This week
import -window root "$SHOTS/3-week.png"
k Escape; sleep 1
k Down Down Return; sleep 1.5                        # Calendar
k Right Right Down Next; sleep 1
k a; sleep 1.5                                       # an event on this day
xdotool type --delay 80 "Dentist visit"; sleep 0.5; k Return; sleep 1.5
k Return; sleep 1; k Return; sleep 1; k Return; sleep 2      # 8 AM, on the hour, save
k Right; sleep 1; k Left; sleep 1.5                # hear the day again
import -window root "$SHOTS/4-calendar.png"
k Return; sleep 1.5                                  # the day menu
k Down Return; sleep 1.5                             # Add an event on this day
xdotool type --delay 80 "Picnic"; sleep 0.5; k Return; sleep 1.5
k Home Return; sleep 1                               # all day
k Down Return; sleep 1; k End Return; sleep 1        # Rings: do not ring
import -window root "$SHOTS/4b-event.png"
k Up Return; sleep 1.5                               # save
import -window root "$SHOTS/5-day.png"
k Return; sleep 1.5; k Down Down Down Down Return; sleep 1; k Down Down Down Down Return; sleep 1.5   # how often: every year
import -window root "$SHOTS/5b-change.png"
k Escape; sleep 1
k Escape; sleep 1; k Escape; sleep 1.5               # back to the main menu
k Down Down Down Down Return; sleep 1                # Add a quick reminder
k Down Return; sleep 1                               # Take my medicine
k Down Return; sleep 1.5                             # In 10 minutes
k Down Down Down Down Down Return; sleep 1.5         # Upcoming events
import -window root "$SHOTS/6-upcoming.png"
k Escape; sleep 1
k Down Down Down Down Down Down Return; sleep 1.5    # Find an event
xdotool type --delay 80 "medicine"; sleep 0.5; k Return; sleep 1.5
import -window root "$SHOTS/7-find.png"
k Escape; sleep 1
k Down Down Down Down Down Down Down Return; sleep 1.5   # Google Calendar
import -window root "$SHOTS/8-google.png"
k Down Down Return; sleep 1.5                        # Merge a calendar file
k Return; sleep 2                                    # the file in Downloads
k Down Down Down Return; sleep 1.5                   # Save my reminders for Google
k Return; sleep 1.5                                  # Paste my Google Calendar address
k Return; sleep 8                                    # use the address I copied
import -window root "$SHOTS/9-google-merged.png"
k Escape; sleep 1
k Down Down Down Down Down Down Down Down Return; sleep 1.5   # Holidays this year
import -window root "$SHOTS/10-holidays.png"
k Escape; sleep 1
sleep 1; cleanup; trap - EXIT
fail=0
for want in "Welcome to Talking Calendar" "Signed in as Tester" "evening, Tester\|morning, Tester\|afternoon, Tester" "Reminder: Test bell" "This week, the next 7 days" "Calendar. Left and Right" "Saved. Take my medicine" "Upcoming events" "1 event with medicine" "New event on .*What is the event" "Saved. Dentist visit, .*at 8 AM" "[A-Z][a-z]*day [0-9]*[^:]*. 1 event: 8 AM, Dentist visit" "does not ring. .* 2 events: all day, Picnic" "2 events: all day, Picnic; 8 AM, Dentist visit" "All day: Picnic" "Rings: No, just show it" "Google Calendar. Not merged" "Merged the file. 1 new" "Saved 4 reminders to" "You copied a calendar address" "Merged with Google Calendar. [0-9]* new" "Holidays, soonest first"; do
  grep -q "SAY: .*$want" "$LOG" && echo "ok: $want" || { echo "MISSING: $want"; fail=1; }
done
P=$D/players/Tester; grep -q "Test bell" "$P/reminders.txt" && grep -q "Take my medicine" "$P/reminders.txt" && grep -q "Choir practice" "$P/reminders.txt" && grep -q "Christmas Day" "$P/reminders.txt" && grep -qP "\tallday\tyearly\t0\t9000000000000\t0\tPicnic" "$P/reminders.txt" && grep -q "^Tester" "$D/players.txt" && grep -q "BEGIN:VEVENT" "$HOME/Desktop/talking-calendar-reminders.ics" && echo "ok: person, reminders and Google events saved" || { echo "MISSING: saved reminders"; fail=1; }
[ -n "${KEEP_LOG:-}" ] && cp "$LOG" "$KEEP_LOG"
[ $fail = 0 ] && echo "Talking Calendar check passed. Pictures are in tests/shots." || { echo "Talking Calendar check failed. Heard:"; grep -v INTERRUPT "$LOG" | tail -40; echo "Program output:"; tail -20 "$T/app.log"; }
exit $fail
