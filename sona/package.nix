# Talking Calendar for Sona and other Linux systems, packaged with Nix.
# Uses the ready-built Linux version (TalkingCalendar-Linux.tar.gz, made with
# "nvgt -c -plinux talking_calendar.nvgt"), and gives it the libraries it needs.
# Speech goes to the running screen reader: Linda answers the Orca speak
# service the program uses, and so does Orca. With no screen reader running,
# it speaks through speech-dispatcher.
# Also installs talking-calendar-reminders, which rings reminders while Talking
# Calendar is closed (install-local.sh runs it once a minute with a user timer).
{ lib, stdenv, fetchurl, makeWrapper, python3, bundle ? null
, dbus, libarchive, libx11, libxext, libxcursor, libxi, libxrandr, libxfixes
, libxscrnsaver, libxrender, libxinerama, libxkbcommon, wayland, libGL
, libpulseaudio, alsa-lib, pipewire, speechd-minimal, udev, libdecor }:

let
  version = "1.3.0";
  libs = [ dbus.lib libarchive.lib libx11 libxext libxcursor libxi libxrandr
    libxfixes libxscrnsaver libxrender libxinerama libxkbcommon wayland libGL
    libpulseaudio alsa-lib pipewire speechd-minimal udev.out libdecor ];
in stdenv.mkDerivation {
  pname = "talking-calendar";
  inherit version;
  src = if bundle != null then bundle else fetchurl {
    url = "https://github.com/sona-groop/talking-calendar/releases/download/v${version}/TalkingCalendar-Linux.tar.gz";
    hash = "sha256-tfFJ0xEnlN2PjlZTWHUuBhwyYyvUORs9yCeiLjHLhho=";
  };
  sourceRoot = ".";
  nativeBuildInputs = [ makeWrapper ];
  buildInputs = [ python3 ];
  # The program keeps its script at the end of the program file: leave it whole.
  dontStrip = true;
  dontPatchELF = true;
  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/talking-calendar $out/bin $out/share/applications
    cp -r TalkingCalendar sounds fonts pictures README.txt CREDITS.txt $out/share/talking-calendar/
    chmod +x $out/share/talking-calendar/TalkingCalendar
    makeWrapper $out/share/talking-calendar/TalkingCalendar $out/bin/talking-calendar \
      --chdir $out/share/talking-calendar \
      --prefix LD_LIBRARY_PATH : ${lib.makeLibraryPath libs}
    install -m755 ${../tools/talking-calendar-reminders} $out/bin/talking-calendar-reminders
    patchShebangs $out/bin/talking-calendar-reminders
    install -m644 ${./talking-calendar.desktop} $out/share/applications/talking-calendar.desktop
    runHook postInstall
  '';
  meta = {
    description = "Talking calendar and reminders that can merge Google Calendar";
    homepage = "https://github.com/sona-groop/talking-calendar";
    license = lib.licenses.agpl3Plus;
    platforms = [ "x86_64-linux" ];
    mainProgram = "talking-calendar";
  };
}
