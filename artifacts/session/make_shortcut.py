import binascii
import struct
import sys
from pathlib import Path

STEAM = Path("/home/alacrity/.steam/debian-installation")
EXE = "/srv/packages/steam-library/steamapps/common/Deadlock/game/bin/win64/deadworks.exe"
STARTDIR = "/srv/packages/steam-library/steamapps/common/Deadlock"
ARGS = ("-game citadel -insecure -dedicated -condebug -netconport 28001 "
        "+map dl_midtown -port 27150 -nosound +tv_enable 0")
NAME = "Deadworks scratch"


def b(s):
    return str(s).encode("utf-8") + b"\x00"


def write_string(key, value):
    return b"\x01" + b(key) + b(value)


def write_int(key, value):
    return b"\x02" + b(key) + struct.pack("<I", int(value) & 0xFFFFFFFF)


def main():
    appid = (binascii.crc32((EXE + NAME).encode("utf-8")) & 0xFFFFFFFF) | 0x80000000
    out = bytearray(b"\x00shortcuts\x00")
    out += b"\x010\x00"
    out += write_int("appid", appid)
    out += write_string("AppName", NAME)
    out += write_string("Exe", '"%s"' % EXE)
    out += write_string("StartDir", '"%s"' % STARTDIR)
    out += write_string("icon", "")
    out += write_string("ShortcutPath", "")
    out += write_string("LaunchOptions", ARGS)
    out += write_int("IsHidden", 0)
    out += write_int("AllowDesktopConfig", 0)
    out += write_int("AllowOverlay", 1)
    out += write_int("OpenVR", 0)
    out += write_string("DevkitGameID", "")
    out += write_int("Devkit", 0)
    out += write_int("LastPlayTime", 0)
    out += b"\x08\x08"
    target_dir = STEAM / "userdata" / "1919245706" / "config"
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / "shortcuts.vdf"
    path.write_bytes(bytes(out))
    print("appid", appid, "bytes", len(out), "path", path)


main()
