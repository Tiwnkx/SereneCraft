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
print("auth", read_packet(s))

commands = [
    "summon minecraft:zombie 0 100 0",
    "execute if entity @e[type=minecraft:zombie] run say ZOMBIE_OK",
    "summon serenecraft:volleyball 0 100 0",
    "execute if entity @e[type=serenecraft:volleyball] run say VOLLEYBALL_OK",
    "summon serenecraft:ancient_champion 0 100 0",
    "summon serenecraft:ancient_champion ~ ~ ~",
    "execute if entity @e[type=serenecraft:ancient_champion] run say CHAMPION_OK",
    "data get entity @e[type=serenecraft:ancient_champion,limit=1] Health",
]
for i, cmd in enumerate(commands, 2):
    s.sendall(pack(i, 2, cmd))
    print(f"$ {cmd}\n  -> {read_packet(s)[2]}")
    time.sleep(0.3)

s.sendall(pack(90, 2, "kill @e[type=minecraft:zombie]"))
print("cleanup zombie ->", read_packet(s)[2])
s.sendall(pack(91, 2, "kill @e[type=serenecraft:ancient_champion]"))
print("cleanup champion ->", read_packet(s)[2])
s.sendall(pack(92, 2, "kill @e[type=serenecraft:volleyball]"))
print("cleanup volleyball ->", read_packet(s)[2])
s.sendall(pack(99, 2, "stop"))
try:
    print("stop ->", read_packet(s))
except Exception as exc:
    print("stop response:", exc)
s.close()
