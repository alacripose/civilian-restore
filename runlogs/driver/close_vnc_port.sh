set -eu
CONF=/etc/nftables.conf
if grep -q 'tcp dport 5900 accept' "$CONF"; then
  sed -i '/tcp dport 5900 accept/d' "$CONF"
  echo "rule-removed"
else
  echo "rule-absent"
fi
nft -f "$CONF"
nft list ruleset | grep -E "dport (22|5900)" || true
