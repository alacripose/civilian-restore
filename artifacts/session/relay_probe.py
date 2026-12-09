"""Send N datagrams at the local relay client so the box relay can count bytes."""
import socket
import sys
import time

port = int(sys.argv[1] if len(sys.argv) > 1 else 27116)
count = int(sys.argv[2] if len(sys.argv) > 2 else 5)
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
for i in range(count):
    s.sendto(b"\xff\xff\xff\xffprobe-%d" % i, ("127.0.0.1", port))
    time.sleep(0.2)
print("sent", count, "datagrams to 127.0.0.1:%d" % port)
