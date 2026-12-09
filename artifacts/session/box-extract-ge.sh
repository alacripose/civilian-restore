set -e
ls /opt/proton/GE-Proton11-14-x86_64 | head -5
rm -rf /opt/ge
mkdir -p /opt/ge
tar -C /opt/ge -xzf /opt/proton/GE-Proton11-14-x86_64.tar.gz
ls /opt/ge | head -5
GE=$(ls -d /opt/ge/GE-Proton11-14-x86_64 2>/dev/null || echo /opt/ge)
echo "GE=$GE"
ls -l "$GE/proton" 2>/dev/null || ls -l "$GE"/*/proton 2>/dev/null | head -2
chmod -R a+rX /opt/ge
chmod 755 "$GE/proton"
cat "$GE/version" 2>/dev/null
