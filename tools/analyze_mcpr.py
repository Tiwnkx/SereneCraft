"""解析 ReplayMod 的 recording.tmcpr，统计每秒数据包数量，找出录像中的"活动密集"片段。

recording.tmcpr 的结构（每帧数据包一条记录）：
    int32 timestamp   (毫秒，相对于录像开始)
    int32 length      (数据包字节数)
    byte[length]      (原始 Minecraft 网络包)

数据包越密集 = 那一秒玩家/世界变化越多 = 越有内容可剪。
"""
from __future__ import annotations

import io
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path


def read_stream(raw: bytes) -> list[tuple[int, int]]:
    """返回 [(timestamp_ms, packet_len), ...]。"""
    out: list[tuple[int, int]] = []
    pos = 0
    n = len(raw)
    while pos + 8 <= n:
        ts, length = struct.unpack_from(">ii", raw, pos)
        pos += 8
        if length < 0 or pos + length > n:
            break
        out.append((ts, length))
        pos += length
    return out


def analyze(path: Path) -> None:
    print(f"=== {path.name} ===")
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        print(f"条目: {names}")
        if "recording.tmcpr" not in names:
            print("没有 recording.tmcpr，跳过")
            return
        raw = zf.read("recording.tmcpr")

    print(f"recording.tmcpr: {len(raw):,} 字节")
    recs = read_stream(raw)
    if not recs:
        print("解析失败：格式不符")
        return

    duration_ms = recs[-1][0]
    print(f"解析到 {len(recs):,} 条数据包，时长 {duration_ms/1000:.1f} 秒")

    # 按秒聚合
    per_sec_pkts: Counter[int] = Counter()
    per_sec_bytes: Counter[int] = Counter()
    for ts, length in recs:
        sec = ts // 1000
        per_sec_pkts[sec] += 1
        per_sec_bytes[sec] += length

    total_sec = duration_ms // 1000 + 1
    print(f"\n{'秒':>5} {'包数':>6} {'字节':>9}  {'活动强度'}")
    peak = max(per_sec_pkts.values()) if per_sec_pkts else 1
    interesting: list[tuple[int, int]] = []
    for sec in range(total_sec):
        p = per_sec_pkts.get(sec, 0)
        b = per_sec_bytes.get(sec, 0)
        bar = "#" * int(p / peak * 50)
        print(f"{sec:5d} {p:6d} {b:9,d}  {bar}")
        interesting.append((sec, p))

    # 找活动段：包数超过中位数的连续区间
    if interesting:
        counts = sorted(c for _, c in interesting)
        median = counts[len(counts) // 2]
        threshold = max(median * 1.5, 5)
        print(f"\n中位数 {median} 包/秒，阈值 {threshold:.0f}")
        segs: list[tuple[int, int]] = []
        start = None
        for sec, p in interesting:
            if p >= threshold:
                if start is None:
                    start = sec
            else:
                if start is not None:
                    if sec - start >= 3:
                        segs.append((start, sec - 1))
                    start = None
        if start is not None and total_sec - start >= 3:
            segs.append((start, total_sec - 1))
        print("候选高活动片段（>=3 秒）:")
        for a, b in segs:
            print(f"  {a:5d}s - {b:5d}s   ({b - a + 1} 秒)")


def main() -> None:
    if len(sys.argv) < 2:
        print("用法: analyze_mcpr.py <file.mcpr> [...]")
        raise SystemExit(2)
    for arg in sys.argv[1:]:
        analyze(Path(arg))
        print()


if __name__ == "__main__":
    main()
