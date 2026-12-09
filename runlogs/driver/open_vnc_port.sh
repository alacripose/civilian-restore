set -eu
CONF=/etc/nftables.conf
[ -f "$CONF.bak-vnc" ] || cp -a "$CONF" "$CONF.bak-vnc"

if grep -q 'tcp dport 5900 accept' "$CONF"; then
  echo "rule-present"
else
  sed -i '/tcp dport 22 accept/a\		tcp dport 5900 accept' "$CONF"
  echo "rule-inserted"
fi

nft -f "$CONF"
echo "== ruleset"
nft list ruleset | grep -E "dport (22|5900)" || true
echo "== unit"
systemctl is-active x0vncserver.service
