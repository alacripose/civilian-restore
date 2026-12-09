
export DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority
echo "== geometry"; xdotool getdisplaygeometry
echo "== hostname"; hostname
echo "== os"; . /etc/os-release && echo "$PRETTY_NAME"
echo "== windows"
xdotool search --name "." 2>/dev/null | while read -r id; do
  n=$(xdotool getwindowname "$id" 2>/dev/null)
  case "$n" in Qt*|pcmanfm*|LXQt*|xdg-*|"") continue ;; esac
  echo "$id|$n|$(xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' ')"
done | head -20
echo "== freebuff process"; pgrep -af "appimage_extracted.*freebuff" | head -2
echo "== orchestrator"; grep -ao "orchestrator listening on http://127.0.0.1:[0-9]*" /home/alacrity/shots/freebuff2.log | tail -1
echo "== link"
w=$(xdotool search --name "Freebuff Desktop" 2>/dev/null | head -1)
copy_link() {
  [ -n "$w" ] || return 0
  xdotool windowactivate --sync "$w" 2>/dev/null || true
  xdotool mousemove --window "$w" 512 363; xdotool click 1; sleep 3
  xdotool mousemove --window "$w" 512 418; xdotool click 1; sleep 2
  xclip -selection clipboard -o 2>/dev/null | grep -oE 'https?://[^ ]+' | head -1
}
link=$(copy_link)
if [ -z "$link" ]; then link=$(copy_link); fi
echo "$link"
echo "== shots"; ls -1 /home/alacrity/shots | tail -8
