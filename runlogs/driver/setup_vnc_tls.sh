set -eu
TLS=/root/.vnc/tls
mkdir -p "$TLS"
cd "$TLS"

if [ ! -s ca-cert.pem ]; then
  openssl req -x509 -newkey ed25519 -nodes -days 3650 \
    -keyout ca-key.pem -out ca-cert.pem \
    -subj "/O=civilian-restore/CN=Civilian Family Internal CA" \
    -addext "basicConstraints=critical,CA:TRUE" \
    -addext "keyUsage=critical,keyCertSign,cRLSign"
fi

if [ ! -s server-cert.pem ]; then
  openssl req -newkey ed25519 -nodes -keyout server-key.pem -out server.csr \
    -subj "/O=civilian-restore/CN=cua-driver"
  openssl x509 -req -in server.csr -CA ca-cert.pem -CAkey ca-key.pem -CAcreateserial \
    -out server-cert.pem -days 825 -sha256 -extfile /root/vnc-server.cnf
fi

chmod 600 ca-key.pem server-key.pem
chmod 644 ca-cert.pem server-cert.pem

echo "== server cert"
openssl x509 -in server-cert.pem -noout -subject -issuer -dates
echo "== san"
openssl x509 -in server-cert.pem -noout -ext subjectAltName | tail -3
echo "== fingerprint"
openssl x509 -in server-cert.pem -noout -fingerprint -sha256
echo "== ca fingerprint"
openssl x509 -in ca-cert.pem -noout -fingerprint -sha256

if systemctl list-units --type=service --all 2>/dev/null | grep -q '^  x0vncserver.service'; then
  systemctl stop x0vncserver.service
fi
pkill -x x11vnc 2>/dev/null || true
pkill -x x0vncserver 2>/dev/null || true
sleep 1

install -m 644 /root/x0vncserver.service /etc/systemd/system/x0vncserver.service

systemctl daemon-reload
systemctl enable --now x0vncserver.service
sleep 2
systemctl is-active x0vncserver.service
ss -ltnp | grep 5900 || true
echo "== log"
tail -6 /root/.vnc/*.log 2>/dev/null || journalctl -u x0vncserver.service -n 8 --no-pager
