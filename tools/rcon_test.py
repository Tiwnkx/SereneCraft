import socket
import struct
import time

HOST, PORT = "127.0.0.1", 25575
PASSWORD = "serenecraft"


def pack(req_id, req_type, body):
    payload = struct.pack("<ii", req_id, req_type) + body.encode("utf-8") + b"\x00\x00"
    return struct.pack("<i", len(payload)) + payload


def recv_exact(sock, n):
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("closed")
        data += chunk
    return data


def read_packet(sock):
    length = struct.unpack("<i", recv_exact(sock, 4))[0]
    payload = recv_exact(sock, length)
    req_id, req_type = struct.unpack("<ii", payload[:8])
    body = payload[8:-2].decode("utf-8", "replace")
    return req_id, req_type, body


s = socket.create_connection((HOST, PORT), timeout=10)
s.sendall(pack(1, 3, PASSWORD))
rid, rtype, body = read_packet(s)
print("auth", rid, rtype, repr(body))
if rid == -1:
    raise SystemExit("RCON auth failed")

commands = [
    "list",
    "summon serenecraft:ancient_champion 0 100 0",
    "execute if entity @e[type=serenecraft:ancient_champion] run say BOSS_OK",
    "data get entity @e[type=serenecraft:ancient_champion,limit=1] Health",
    "setblock 0 100 0 serenecraft:volleyball_net",
    "setblock 0 100 0 minecraft:air",
    "kill @e[type=serenecraft:ancient_champion]",
]
for i, cmd in enumerate(commands, 2):
    s.sendall(pack(i, 2, cmd))
    rid, rtype, body = read_packet(s)
    print(f"$ {cmd}\n  -> {body}")
    time.sleep(0.3)

s.sendall(pack(99, 2, "stop"))
try:
    print("stop ->", read_packet(s))
except Exception as exc:
    print("stop response:", exc)
s.close()
