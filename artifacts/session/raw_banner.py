import socket
import sys

host = sys.argv[1] if len(sys.argv) > 1 else "192.168.0.15"
port = int(sys.argv[2]) if len(sys.argv) > 2 else 22
sock = socket.create_connection((host, port), timeout=6)
sock.settimeout(4)
try:
    data = sock.recv(200)
except socket.timeout:
    data = b"<no bytes in 4s>"
finally:
    sock.close()
print(repr(data))
