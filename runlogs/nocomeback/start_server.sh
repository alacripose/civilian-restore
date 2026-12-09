#!/bin/sh
export HOME=/home/alacrity
export DISPLAY=:99
export SteamAppId=1422450
export SteamGameId=1422450
export SteamAppUser=alacriprime
export STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation
export STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic
export STEAM_COMPAT_MOUNTS=/mnt/d
export PROTON_USE_XALIA=0
export WINEDEBUG=-all
export DOTNET_ROOT='Z:/home/alacrity/.dotnet-win'
export DEADLOCK_CLASSIC_STORE=/srv/deadlock-classic/state/deadlock-classic
cd /srv/packages/steam-library/steamapps/common/Deadlock || exit 1
exec /opt/ge/GE-Proton11-14-x86_64/proton run ./game/bin/win64/deadworks.exe \
  -dedicated -insecure -game citadel -allow-no-lobby-connect \
  +map dl_midtown +sv_cheats 1 -port 27117
