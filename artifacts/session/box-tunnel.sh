echo local:; curl -s -o /dev/null -w "%{http_code}
" --max-time 5 http://127.0.0.1:8797/health; echo tunnel-log:; tail -3 /srv/deadlock-classic/session/tunnel.log 2>/dev/null | cut -c1-160; ls /srv/deadlock-classic/session/*.log 2>/dev/null
