echo "--- last run output ---"
cat /tmp/dw-now.out 2>/dev/null | tail -30
echo "--- steam.inf ---"
ls -l /srv/packages/steam-library/steamapps/common/Deadlock/game/steam.inf 2>/dev/null || echo "no steam.inf on box"
echo "--- dumps ---"
find /home/alacrity/.proton/deadlock-classic /srv/packages/steam-library/steamapps/common/Deadlock -name "*.dmp" -o -name "*.mdmp" 2>/dev/null | head -5
echo "--- console dir ---"
ls -ld /srv/packages/steam-library/steamapps/common/Deadlock/game/citadel
date -u +%H:%M:%S
