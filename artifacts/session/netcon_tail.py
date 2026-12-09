"""Tail the live client console exposed by `session connect --client-netcon`."""
import socket
import sys
import time

host, port = "127.0.0.1", int(sys.argv[1] if len(sys.argv) > 1 else 27200)
send = sys.argv[2] if len(sys.argv) > 2 else None
seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0

s = socket.create_connection((host, port), timeout=5)
s.setblocking(False)
if send:
    s.sendall((send + "\n").encode())
end = time.time() + seconds
buf = b""
while time.time() < end:
    try:
        chunk = s.recv(8192)
        if not chunk:
            break
        buf += chunk
    except BlockingIOError:
        time.sleep(0.2)
text = buf.decode("utf-8", "replace")
print(text[-4000:])
