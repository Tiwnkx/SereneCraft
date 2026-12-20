"""解析 ReplayMod 录像的包类型，定位"玩家真的在做事"的片段。

切分规则（已验证）：每条记录 = int32 大端 timestamp(ms) + int32 大端 length + length 字节 packet。
packet 内容是：VarInt packetId + payload（ReplayMod 已去掉长度前缀）。

统计人类可感知的"动作包"：
  0x09 Block Action / 0x0A Block Update  —— 方块变化（挖/放/作物生长）
  0x63/0x65 附近 Sound Effect / Particle —— 动作音效与粒子
  0x01 Spawn Entity                     —— 生成实体（球、BOSS、掉落物）
  0x2D/0x2E/0x38 ... Entity Move        —— 实体移动
然后按秒汇总，找出动作密集段。
"""
from __future__ import annotations

import struct
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

# 1.20.1 play 阶段 Server->Client 包 id（部分）
NAMES = {
    0x01: "spawn_entity",
    0x02: "spawn_xp_orb",
    0x03: "spawn_player",
    0x04: "entity_anim",
    0x05: "stats",
    0x08: "block_entity_data",
    0x09: "block_action",
    0x0A: "block_update",
    0x0B: "boss_bar",
    0x0C: "server_difficulty",
    0x0E: "chat",
    0x10: "tab_complete",
    0x15: "set_container_slot",
    0x16: "set_equipment",
    0x19: "set_health",
    0x1C: "set_time",
    0x25: "entity_velocity",
    0x28: "entity_pos",
    0x29: "entity_pos_rot",
    0x2C: "entity_head_rot",
    0x2E: "entity_metadata",
    0x3B: "entity_teleport",
    0x40: "update_advancements",
    0x42: "update_attributes",
    0x50: "set_title_text",
    0x53: "sound_effect",
    0x59: "level_event",
    0x5B: "particle",
    0x64: "place_ghost",
}

# 人类可见的"做事"包
ACTION_IDS = {
    0x09: "block_action",
    0x0A: "block_update",
    0x01: "spawn_entity",
    0x02: "spawn_xp_orb",
    0x04: "entity_anim",
    0x16: "set_equipment",
    0x19: "set_health",
    0x1C: "set_time",
    0x25: "entity_velocity",
    0x2E: "entity_metadata",
    0x3B: "entity_teleport",
    0x42: "update_attributes",
    0x53: "sound_effect",
    0x5B: "particle",
    0x5C: "particle_extra",
    0x59: "level_event",
}


def read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        if pos >= len(buf):
            return -1, pos
        b = buf[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, pos
        shift += 7
        if shift > 35:
            return -1, pos


def analyze(path: Path) -> None:
    print(f"=== {path.name} ===")
    with zipfile.ZipFile(path) as zf:
        raw = zf.read("recording.tmcpr")

    pos = 0
    n = len(raw)
    n_records = 0
    last_ts = 0
    id_counter: Counter[int] = Counter()
    per_sec_actions: dict[int, Counter[str]] = defaultdict(Counter)
    samples: list[tuple[int, int, bytes]] = []

    while pos + 8 <= n:
        ts, length = struct.unpack_from(">ii", raw, pos)
        pos += 8
        if length < 0 or pos + length > n:
            break
        body = raw[pos:pos + length]
        pos += length
        n_records += 1
        last_ts = ts
        pid, _ = read_varint(body, 0)
        id_counter[pid] += 1
        if len(samples) < 6 and ts < 5000:
            samples.append((ts, pid, body[:24]))
        if pid in ACTION_IDS:
            per_sec_actions[ts // 1000][ACTION_IDS[pid]] += 1

    print(f"记录 {n_records:,} 条，时长 {last_ts/1000:.1f}s")
    print("\n包 id 分布 top 20:")
    total = sum(id_counter.values())
    for pid, cnt in id_counter.most_common(20):
        name = NAMES.get(pid, "?")
        print(f"  0x{pid:02x} {name:<20} {cnt:8,d}  {cnt/total*100:5.1f}%")
    print("\n前几条样例(ts, id, 头字节):")
    for ts, pid, head in samples:
        print(f"  {ts:6d}ms 0x{pid:02x} {head.hex(' ')}")

    if not per_sec_actions:
        print("\n没有动作包")
        return

    # 每秒动作包总数
    secs = sorted(per_sec_actions)
    print(f"\n{'秒':>5} " + " ".join(f"{k[:9]:>9}" for k in
          ["block_update", "sound_effect", "spawn_entity", "block_action"]))
    peak = max(sum(c.values()) for c in per_sec_actions.values())
    hot: list[tuple[int, int]] = []
    for s in secs:
        c = per_sec_actions[s]
        tot = sum(c.values())
        bar = "#" * int(tot / peak * 40) if peak else ""
        print(f"{s:5d} {c.get('block_update',0):9d} {c.get('sound_effect',0):9d} "
              f"{c.get('spawn_entity',0):9d} {c.get('block_action',0):9d}  {bar}")
    for s in secs:
        hot.append((s, sum(per_sec_actions[s].values())))

    # 滑动窗口找热点：3 秒窗口内动作包最多
    print("\n最热的 3 秒窗口:")
    ranked = sorted(hot, key=lambda x: -x[1])[:15]
    for s, c in ranked:
        print(f"  {s:5d}s  {c:5d} 个动作包")


def main() -> None:
    for arg in sys.argv[1:]:
        analyze(Path(arg))
        print()


if __name__ == "__main__":
    main()
