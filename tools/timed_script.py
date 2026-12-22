#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成与成片字幕同步的《台词同步文本.txt》（段落时间轴 + 逐句时间轴）。

用法: python tools/timed_script.py <run目录>
读取: <run>/script.txt、<run>/talkcraft/remotion/src/timing.json、cues.json
输出: <run>/台词同步文本.txt
"""
import json
import sys
from pathlib import Path


def mmss(t):
    m = int(t // 60)
    s = t - m * 60
    return f"{m:02d}:{s:04.1f}"


def build(rd):
    src = rd / "talkcraft" / "remotion" / "src"
    timing = json.loads((src / "timing.json").read_text(encoding="utf-8"))
    cues = json.loads((src / "cues.json").read_text(encoding="utf-8"))
    tparas = timing.get("paragraphs") or []
    chars = timing.get("chars") or []
    paras = [p.strip() for p in (rd / "script.txt").read_text(encoding="utf-8").split("\n\n") if p.strip()]
    if len(paras) != len(tparas):
        # script 分段与 timing 不一致时，以 timing 为准重建段落文本
        paras = ["".join(c["ch"] for c in chars[p["charStart"]:p["charEnd"]]) for p in tparas]
    title = "台词同步文本"
    st = rd / "state.json"
    if st.exists():
        try:
            title = json.loads(st.read_text(encoding="utf-8")).get("title") or title
        except Exception:
            pass
    total = float(timing.get("totalSec") or (cues[-1]["end"] if cues else 0))
    lines = [
        f"《{title}》台词同步文本",
        f"成片时长：{mmss(total)}（{total:.2f}s） · 共 {len(paras)} 段 · {len(cues)} 句",
        "说明：时间码与成片逐句字幕同步；「段落时间轴」按意群，「逐句时间轴」为画面底部字幕的实际出现时间。",
        "",
        "=" * 60,
        "一、段落时间轴",
        "=" * 60,
    ]
    for i, (p, tp) in enumerate(zip(paras, tparas)):
        lines += ["", f"【第 {i} 段】{mmss(tp['start'])} – {mmss(tp['end'])}", p]
    lines += ["", "=" * 60, "二、逐句时间轴（画面字幕同步版）", "=" * 60]
    for c in cues:
        lines.append(f"[{mmss(c['start'])} → {mmss(c['end'])}]  {c['text'].strip()}")
    out = rd / "台词同步文本.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8-sig", newline="\r\n")
    return out, len(paras), len(cues)


def main():
    if len(sys.argv) < 2:
        print("用法: python tools/timed_script.py <run目录>")
        return 2
    rd = Path(sys.argv[1])
    src = rd / "talkcraft" / "remotion" / "src"
    for p in (rd / "script.txt", src / "timing.json", src / "cues.json"):
        if not p.exists():
            print(f"ERR MISSING {p}")
            return 1
    out, np, nc = build(rd)
    print(f"OK {out} | {np} 段 · {nc} 句")
    return 0


if __name__ == "__main__":
    sys.exit(main())
