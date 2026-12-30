#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
# Opens Talking Calendar on one holiday (with a pretend clock) in a private
# test setup, like linux_check.sh, and records what it plays. Nothing reaches
# your screen, speakers or screen reader.
# Run: tests/holiday_check.sh DATE HOLIDAY_ID "WORDS SAID FIRST" [DISPLAY_NUMBER]
#   FAKETIME_LIB=.../libfaketime.so.1 is needed. KEEP_SOUND=file.wav keeps the recording.
# YEAR=2027 also waits for the year on New Year's Day.
# With WALK=1 it signs in the day before, then walks onto the holiday in the
# calendar, opens Celebrate there, and tries the setting.
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
APP=${APP:-$HERE/result/bin/talking-calendar}
DAY=$1; ID=$2; WORDS=$3; NUM=${4:-88}
if [ -z "${TC_PRIVATE:-}" ]; then
  T=$(mktemp -d /tmp/tctest.XXXX); mkdir -p "$T/run" "$T/home"; chmod 700 "$T/run"
  unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  TC_PRIVATE=1 XDG_RUNTIME_DIR="$T/run" HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" XDG_DATA_HOME="$T/home/.local/share" \
    APP="$APP" T="$T" dbus-run-session -- "$0" "$@"; rc=$?
  rm -rf "$T"; exit $rc
fi
case "$XDG_RUNTIME_DIR" in /tmp/tctest.*) ;; *) echo "Not in the private setup, stopping."; exit 1;; esac
SHOTS=$HERE/tests/shots; mkdir -p "$SHOTS"
LOG=$T/spoken.txt; : > "$LOG"
G=""; FL=""; SPD=""; XVFB=""; PA=""; REC=""
cleanup() { kill $G $REC $FL $SPD $XVFB $PA 2>/dev/null; sleep 1; kill -9 $G 2>/dev/null; }
trap cleanup EXIT
pulseaudio -n --daemonize=no --exit-idle-time=-1 -L "module-null-sink rate=48000" -L module-native-protocol-unix >/dev/null 2>&1 & PA=$!
python3 "$HERE/tests/fake_linda.py" "$LOG" & FL=$!
Xvfb :$NUM -screen 0 1280x1000x24 -nolisten tcp >/dev/null 2>&1 & XVFB=$!
mkdir -p "$T/bin"
for b in speech-dispatcher spd-say; do printf '#!/bin/sh\nexit 0\n' > "$T/bin/$b"; chmod +x "$T/bin/$b"; done
python3 "$HERE/tests/fake_speechd.py" "$T/run/speechd.sock" "$LOG" & SPD=$!
export PATH="$T/bin:$PATH" SPEECHD_ADDRESS="unix_socket:$T/run/speechd.sock"
[ "$(command -v speech-dispatcher)" = "$T/bin/speech-dispatcher" ] || { echo "Stand-in not found first, stopping."; exit 1; }
sleep 2
export DISPLAY=:$NUM
k() { for key in "$@"; do xdotool key "$key"; sleep 0.5; done; }
shot() { import -window root "$SHOTS/$ID-$1.png"; }
parec --format=s16le --rate=48000 --channels=2 --file-format=wav "$T/heard.wav" & REC=$!
LD_PRELOAD=$FAKETIME_LIB FAKETIME="@$DAY 10:00:00" FAKETIME_DONT_FAKE_MONOTONIC=1 "$APP" >"$T/app.log" 2>&1 & G=$!
sleep 4
k Return; sleep 1
xdotool type --delay 60 "Tester"; sleep 0.4; k Return; sleep 1
k Return
fail=0
want() { grep -q "SAY: .*$1" "$LOG" && echo "ok: $1" || { echo "MISSING: $1"; fail=1; }; }
if [ -z "${WALK:-}" ]; then
  sleep 9; shot open; sleep "${LONG:-12}"; [ -n "${YEAR:-}" ] && { shot year; sleep 8; want "and the year $YEAR"; }
  want "$WORDS"; want "Today is"; want "Main menu"
  grep -n "SAY" "$LOG" | grep -A2 "$WORDS" | grep -q "Today is" && echo "ok: the day is told after the celebration" || { echo "MISSING: order"; fail=1; }
else
  sleep 3; k Down Down Return; sleep 2      # the calendar
  k Right; sleep 6.5; [ -n "${YEAR:-}" ] && sleep 11; shot calendar         # onto the holiday, and wait
  k Left; sleep 0.5; k Right Return; sleep 1.5; shot day   # the day menu
  k Return; sleep 7; shot celebrate; k Escape; sleep 1.5
  want "Celebrate"; want "$WORDS"
  k Escape; sleep 1; k Escape; sleep 1.2
  for i in 1 2 3 4 5 6 7 8 9; do k Down; done; k Return; sleep 1; k Down Down; k Return; sleep 1; k Down Down
  want "Holiday characters and fireworks: come by themselves"; want "Holiday characters and fireworks: only when I choose"
  grep -rq "party=0" "$XDG_DATA_HOME/SonaGroop" && echo "ok: the setting is saved" || { echo "MISSING: setting"; fail=1; }
fi
kill $REC; sleep 0.5
[ -n "${KEEP_SOUND:-}" ] && cp "$T/heard.wav" "$KEEP_SOUND"
[ -n "${KEEP_WORDS:-}" ] && cp "$LOG" "$KEEP_WORDS"
[ $fail = 0 ] && echo "Holiday check $ID passed." || { echo "Holiday check $ID failed. Heard:"; grep SAY "$LOG" | tail -30; tail -5 "$T/app.log"; }
exit $fail
