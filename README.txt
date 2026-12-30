Talking Calendar v1.3.0
A talking calendar and reminders, and nothing else to get in the way.
It can merge your Google Calendar.
For Windows, Linux and Sona, and Android.
Made with NVGT (NonVisual Gaming Toolkit)
Primary owners: Joshua Hildebrand and Carol Weeks

WHAT IT DOES
------------
- Today: the date, today's events, and what is on tomorrow.
- This week: the next 7 days, one day on each line.
- Calendar: move around by day, week and month and hear the events of each
  day. Days with events ring a small bell, holidays get a sparkle. Enter
  opens a day, with its events in a list.
- Events: press A on a day in the calendar, or choose Add an event in the
  main menu. Type its name, choose the time (or all day), then Save this
  event. Before saving you can also choose how often it comes, and whether
  it rings and how early, or just shows on the calendar. To change or delete
  an event, open its day and choose the event.
- Quick reminders: choose the words or type your own, then the day, the time (or
  all day), how often (once, every day, week, month or year), and how early
  to warn you. When a reminder is due a chime plays and it is spoken. Choose
  Got it, or snooze for 10 minutes or an hour.
- Find an event: type a word and hear every event with it.
- Holidays this year, with "Remind me every year".
- Holidays come to life, with a sound and a picture:
  New Year's Day: fireworks exploding. The last ones make the numbers of the
  year in the sky, and a voice says Happy New Year and the year.
  Fourth of July: fireworks exploding.
  Valentine's Day: hearts and Cupid's bow.
  St. Patrick's Day: a leprechaun shouts Happy St. Patrick's Day.
  April Fools' Day: a jokester yells April Fools.
  Easter: the Easter Bunny says Happy Easter.
  Mother's Day: a mom says Happy Mother's Day.
  Father's Day: a dad says Happy Father's Day.
  Halloween: a ghost, a vampire, a witch and a monster shout Happy Halloween.
  Thanksgiving: turkeys gobble Happy Thanksgiving.
  Christmas: Santa Claus says Merry Christmas.
  They come when you sign in on that day, and when you stop on that day in
  the calendar. To hear one any time, choose Holidays this year, then the
  holiday, then Celebrate. An arrow key, Enter or Escape goes on. Settings can
  stop them from coming by themselves.
- Google Calendar: merge your Google Calendar events (see below).
- Everyone signs in with their name, with a PIN if they want one, so each
  person has their own reminders and settings.
- Everything is spoken through your screen reader (NVDA, Linda or Orca,
  TalkBack). There are also pictures, mouse and touch for people who see.
- On Linux and Sona, reminders ring even while Talking Calendar is closed,
  with a chime, a spoken message and a pop-up note. On Windows and Android,
  keep it open for reminders to ring.

GOOGLE CALENDAR
Choose Google Calendar in the main menu. No Google sign-in is needed.
1. On a computer, open calendar.google.com in a web browser.
2. Open Settings. Under Settings for my calendars, choose your calendar,
   then Integrate calendar.
3. Copy the Secret address in iCal format. It ends in basic.ics. Keep it
   private: anyone with it can read your calendar.
4. In Talking Calendar choose Google Calendar, then Paste my Google
   Calendar address. If you copied it, it is used right away. You can also
   press Control V in the typing field.
Your events show on the calendar and ring like reminders. Talking Calendar
merges again when you sign in and every 30 minutes while it is open.
Events changed or deleted in Google change or go away here too. If you
change or delete a Google event in Talking Calendar, it stays the way you
left it. You can turn ringing off (the events just show), choose how early
new events warn you, or stop merging and remove them all.
Also there:
- Merge a calendar file (.ics) from Downloads, Desktop or Documents, for
  example from Google Calendar's Settings, Import and export, Export. These
  events are added once and do not update.
- Save my reminders for Google Calendar to import: writes
  talking-calendar-reminders.ics to your Desktop. In Google Calendar on the
  web, Settings, Import and export, import that file.
Merging is one way, from Google into Talking Calendar; it never changes
your Google Calendar. Repeating events are filled in 120 days ahead.

KEYS
----
Menus: arrows to move, Enter to choose, Escape to go back. S says the date
and time.
Calendar: Left and Right a day, Up and Down a week, Page Up and Page Down a
month, Home for today, Enter opens the day, S or Space says the whole day,
A adds an event on that day, F1 for help.
Typing fields: Control V pastes, Backspace deletes, Up reads it back, Enter
is done, Escape cancels.
Phones: swipe to move, double tap to choose, Back to go back, tap and hold
to hear the date and time. A three-finger double tap chooses where speech
goes.

WHERE THINGS ARE KEPT
---------------------
One folder for each person:
Linux: ~/.local/share/SonaGroop/TalkingCalendar/players/NAME
Windows: %APPDATA%\SonaGroop\TalkingCalendar\players\NAME
reminders.txt holds the reminders, settings.cfg the settings, google.txt
the Google Calendar address and choices, google_ids.txt which reminders
came from Google. A PIN is kept only as a check code, never as the PIN
itself. A PIN keeps family members from opening each other's reminders by
accident; it is not strong security.

INSTALL ON SONA OR LINUX
------------------------
From this folder: sona/install-local.sh
It adds Talking Calendar to the menu under Office, and starts the reminder
helper (a systemd user timer that checks once a minute).
To remove it: sona/install-local.sh remove
Your reminders stay.

BUILD
-----
Sounds: nix-shell -p 'python3.withPackages(p: [p.numpy])' --run 'python3 tools/generate_sounds.py'
Every menu sound is made from scratch: uncompressed 24-bit, 48,000 Hz WAV.
Holiday sounds: tools/celebration_voices.py, then tools/make_celebrations.py.
Holiday pictures: tools/make_pictures.py. See CREDITS.txt for who made what.
Tests: nvgt tests/test_dates.nvgt and nvgt tests/test_google.nvgt
Whole program, hidden test setup: see tests/linux_check.sh
Linux: nvgt -c -plinux talking_calendar.nvgt, rename the result to
TalkingCalendar-Linux.tar.gz, then nix-build
Windows: nvgt -c -pwindows talking_calendar.nvgt
Android: tools/build-android.sh

The calendar, reminder and Google Calendar code is shared with Holiday
Season Fun, which adds holiday and season games.

Copyright (C) 2026 Carol and Josh (jhdrummer3).
License: GNU Affero General Public License 3 or later, see LICENSE.
