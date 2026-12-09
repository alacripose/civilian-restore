python3 -c 'import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.settimeout(4);s.sendto(bytes([255,255,255,255])+b"TSource Engine Query"+bytes([0]),("127.0.0.1",27115));d,a=s.recvfrom(4096);print("reply",len(d),"bytes from",a);print(d[:120])'
echo "=== engine console tail ==="
tail -6 /srv/deadlock-classic/session/server-27115.log 2>/dev/null | cut -c1-160
date -u +%H:%M:%S
