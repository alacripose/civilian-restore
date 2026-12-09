G=/srv/packages/steam-library/steamapps/common/Deadlock
cd "$G" && find game -type f -printf "%P %s\n" | sort > /tmp/box-files.txt
wc -l /tmp/box-files.txt
grep -c "\.vpk" /tmp/box-files.txt
