#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""口播配音后处理：压缩长停顿 + 提速 + 响度归一，并同步重排 timing.json / cues.json / *.srt 时间轴。

只依赖标准库 + ffmpeg（atempo / loudnorm）。适用于 talkcraft 工程已生成、D2 首镜通过后，
用户反馈「语速偏慢 / 停顿太长 / 人声偏小」又不想重新 TTS 的情况。

典型用法：
  python tools/audio_rework.py --wav state/runs/<run>/voiceover.wav \
      --src state/runs/<run>/talkcraft/remotion/src \
      --out state/runs/<run>/voiceover.wav --dry-run   # 先看会砍掉多少秒
  python tools/audio_rework.py ... （去掉 --dry-run 正式执行）

说明：
- --out 可与 --wav 相同：覆盖前自动把原文件备份为 <wav>.bak
- --src 里的 timing.json / cues.json / *.srt 首次修改前备份为 <name>.bak
- 时间映射：newT = warp(t) / speed；warp 把每个长静音线性压缩到 keep 秒
- 场景锚点（SHOTS / at(...) 字面量 / Root.tsx 时长）不在自动重排范围内，需按新 timing.json 手工同步
"""
import argparse
import array
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent


def die(code, msg):
    sys.stdout.write(f"ERR {code}: {msg}\n")
    sys.exit(2)


# ---------------- WAV（16-bit PCM） ----------------

def read_wav(path):
    try:
        w = wave.open(str(path), "rb")
    except (OSError, wave.Error) as e:
        die("WAV_OPEN", f"读不了 {path}: {e}")
    ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = w.readframes(n)
    w.close()
    if sw != 2:
        die("WAV_FORMAT", f"只支持 16-bit PCM wav（当前 {sw * 8}-bit）；先 ffmpeg -i in.wav -c:a pcm_s16le out.wav")
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()
    return sr, ch, a


def detect_silences(samples, sr, ch, thr_db, min_silence, win=0.02):
    """按 20ms 窗口 RMS 找低于 thr_db 的连续静音段，返回 [(start, end)]（秒）。"""
    wf = max(1, int(round(sr * win)))
    step = wf * ch
    nwin = (len(samples) // ch) // wf
    amp = 32768.0 * (10.0 ** (thr_db / 20.0))
    limit = amp * amp
    runs = []
    start = None
    for i in range(nwin):
        s = samples[i * step:(i + 1) * step]
        quiet = (sum(v * v for v in s) / len(s)) < limit
        if quiet and start is None:
            start = i
        elif not quiet and start is not None:
            if (i - start) * win >= min_silence - 1e-9:
                runs.append((start * win, i * win))
            start = None
    if start is not None and (nwin - start) * win >= min_silence - 1e-9:
        runs.append((start * win, nwin * win))
    return runs


def para_boundaries(timing):
    ps = timing.get("paragraphs") or []
    pts = []
    for i in range(len(ps) - 1):
        a, b = ps[i].get("end"), ps[i + 1].get("start")
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            pts.append((a + b) / 2.0)
    return pts


def plan_cuts(silences, para_pts, pause, para_pause, tol=0.08):
    """每个长静音压缩到 keep 秒（段落边界用 para_pause）；收益 <0.02s 的不动。"""
    cuts = []
    for a, b in silences:
        keep = para_pause if any(a - tol <= p <= b + tol for p in para_pts) else pause
        if b - a > keep + 0.02:
            cuts.append((a, b, keep))
    return cuts


def warp_time(t, cuts):
    """把旧时间轴 t 映射到压缩后（未提速）的时间轴。"""
    cut = 0.0
    for a, b, keep in cuts:
        if t >= b:
            cut += (b - a) - keep
        elif t > a:
            return a + (t - a) * (keep / (b - a)) - cut
        else:
            break
    return t - cut


def write_trimmed(path, samples, sr, ch, cuts):
    out = array.array("h")
    pos = 0
    for a, b, keep in cuts:
        af, bf, kf = int(round(a * sr)), int(round(b * sr)), int(round(keep * sr))
        out.extend(samples[pos * ch:af * ch])
        out.extend(samples[af * ch:(af + kf) * ch])
        pos = bf
    out.extend(samples[pos * ch:])
    if sys.byteorder == "big":
        out.byteswap()
    w = wave.open(str(path), "wb")
    w.setnchannels(ch)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(out.tobytes())
    w.close()


# ---------------- ffmpeg ----------------

def find_ffmpeg(explicit=""):
    if explicit:
        return explicit
    for cand in (os.environ.get("FFMPEG_BIN"), shutil.which("ffmpeg")):
        if cand and Path(cand).exists():
            return cand
    cfg = ROOT / "config.json"
    if cfg.exists():
        try:
            v = json.loads(cfg.read_text(encoding="utf-8")).get("ffmpeg")
            if v and Path(v).exists():
                return v
        except (OSError, ValueError):
            pass
    die("FFMPEG_MISSING", "找不到 ffmpeg：加 --ffmpeg <路径>、设 FFMPEG_BIN，或运行 sop.py setup 配置")


def atempo_chain(speed):
    parts = []
    s = speed
    while s > 2.0:
        parts.append("atempo=2.0")
        s /= 2.0
    while s < 0.5:
        parts.append("atempo=0.5")
        s /= 0.5
    parts.append(f"atempo={s:.5f}")
    return ",".join(parts)


# ---------------- 时间轴重排 ----------------

def remap_timing(timing, f):
    out = json.loads(json.dumps(timing))
    if isinstance(out.get("totalSec"), (int, float)):
        out["totalSec"] = round(f(out["totalSec"]), 2)
    for key in ("paragraphs", "cues", "chars", "asrSegments"):
        for item in out.get(key) or []:
            if not isinstance(item, dict):
                continue
            for k in ("start", "end"):
                if isinstance(item.get(k), (int, float)):
                    item[k] = round(f(item[k]), 3)
    return out


def remap_cues(cues, f):
    out = json.loads(json.dumps(cues))
    items = out if isinstance(out, list) else out.get("cues") if isinstance(out, dict) else None
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                for k in ("start", "end"):
                    if isinstance(item.get(k), (int, float)):
                        item[k] = round(f(item[k]), 3)
    return out


TS_RE = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})(\s*-->\s*)(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")


def _fmt_ts(sec):
    ms = max(0, int(round(sec * 1000)))
    return f"{ms // 3600000:02d}:{(ms // 60000) % 60:02d}:{(ms // 1000) % 60:02d},{ms % 1000:03d}"


def _ts_sec(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def remap_srt(text, f):
    def sub(m):
        a = _ts_sec(m.group(1), m.group(2), m.group(3), m.group(4))
        b = _ts_sec(m.group(6), m.group(7), m.group(8), m.group(9))
        return _fmt_ts(f(a)) + m.group(5) + _fmt_ts(f(b))
    return TS_RE.sub(sub, text)


def backup_once(path):
    bak = path.with_name(path.name + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def apply_src(src, f):
    updated = []
    timing_path = src / "timing.json"
    if timing_path.exists():
        data = json.loads(timing_path.read_text(encoding="utf-8"))
        backup_once(timing_path)
        timing_path.write_text(json.dumps(remap_timing(data, f), ensure_ascii=False, indent=1), encoding="utf-8")
        updated.append(timing_path.name)
    cues_path = src / "cues.json"
    if cues_path.exists():
        data = json.loads(cues_path.read_text(encoding="utf-8"))
        backup_once(cues_path)
        cues_path.write_text(json.dumps(remap_cues(data, f), ensure_ascii=False, indent=1), encoding="utf-8")
        updated.append(cues_path.name)
    for srt in sorted(src.glob("*.srt")):
        txt = srt.read_text(encoding="utf-8-sig")
        backup_once(srt)
        srt.write_text(remap_srt(txt, f), encoding="utf-8")
        updated.append(srt.name)
    return updated


# ---------------- 自检（纯逻辑，不需要 ffmpeg） ----------------

def selftest():
    sr, ch = 24000, 1
    tone = array.array("h", [int(12000 * math.sin(2 * math.pi * 440 * i / sr)) for i in range(sr * 2)])
    quiet = lambda sec: array.array("h", [0] * int(sr * sec))
    s = tone + quiet(1.5) + array.array("h", [int(12000 * math.sin(2 * math.pi * 440 * i / sr)) for i in range(int(sr * 1.5))]) + quiet(2.5) + tone[:sr // 2]
    sil = detect_silences(s, sr, ch, -38, 0.4)
    assert len(sil) == 2, sil
    assert abs(sil[0][0] - 2.0) < 0.03 and abs(sil[0][1] - 3.5) < 0.03, sil
    assert abs(sil[1][0] - 5.0) < 0.03 and abs(sil[1][1] - 7.5) < 0.03, sil
    cuts = plan_cuts(sil, [3.5], 0.45, 0.60)
    assert len(cuts) == 2 and abs(cuts[0][2] - 0.60) < 1e-9 and abs(cuts[1][2] - 0.45) < 1e-9, cuts
    assert abs(warp_time(2.75, cuts) - 2.30) < 1e-9, warp_time(2.75, cuts)
    assert abs(warp_time(3.5, cuts) - 2.60) < 1e-9, warp_time(3.5, cuts)
    assert abs(warp_time(8.0, cuts) - 5.05) < 1e-9, warp_time(8.0, cuts)
    f = lambda t: warp_time(t, cuts) / 1.10
    tm = {"totalSec": 8.0,
          "paragraphs": [{"start": 0.0, "end": 3.5}, {"start": 3.5, "end": 8.0}],
          "cues": [{"start": 0.0, "end": 8.0, "text": "x"}],
          "chars": [{"i": 0, "ch": "a", "start": 0.0, "end": 8.0}]}
    out = remap_timing(tm, f)
    assert out["totalSec"] == 4.59 and out["chars"][0]["end"] == 4.591, out
    assert tm["chars"][0]["end"] == 8.0, "input must stay untouched"
    assert remap_srt("1\n00:00:00,000 --> 00:00:08,000\nhi\n", f) == "1\n00:00:00,000 --> 00:00:04,591\nhi\n"
    print("SELFTEST OK")


# ---------------- 主流程 ----------------

def main():
    ap = argparse.ArgumentParser(description="压缩长停顿 + 提速 + 响度归一 + 时间轴重排")
    ap.add_argument("--wav", help="输入配音 wav（16-bit PCM）")
    ap.add_argument("--src", help="talkcraft remotion/src 目录（含 timing.json / cues.json / *.srt）")
    ap.add_argument("--out", help="输出 wav（默认 <输入名>_reworked.wav）")
    ap.add_argument("--speed", type=float, default=1.10, help="语速倍率（默认 1.10）")
    ap.add_argument("--pause", type=float, default=0.45, help="普通停顿保留秒数（默认 0.45）")
    ap.add_argument("--para-pause", type=float, default=0.60, help="段落边界停顿保留秒数（默认 0.60）")
    ap.add_argument("--silence-db", type=float, default=-38.0, help="静音阈值 dBFS（默认 -38）")
    ap.add_argument("--min-silence", type=float, default=0.40, help="只处理不短于该值的静音（默认 0.40s）")
    ap.add_argument("--lufs", type=float, default=-15.0, help="loudnorm 目标响度 I（默认 -15）")
    ap.add_argument("--tp", type=float, default=-1.5, help="loudnorm 真峰值 TP（默认 -1.5）")
    ap.add_argument("--lra", type=float, default=11.0, help="loudnorm LRA（默认 11）")
    ap.add_argument("--ffmpeg", default="", help="ffmpeg 路径（默认自动找）")
    ap.add_argument("--dry-run", action="store_true", help="只打印会怎么改，不写任何文件")
    ap.add_argument("--selftest", action="store_true", help="跑纯逻辑自检")
    a = ap.parse_args()

    if a.selftest:
        selftest()
        return
    if not a.wav:
        ap.error("--wav 必填（或用 --selftest）")
    wav = Path(a.wav)
    if not wav.exists():
        die("WAV_MISSING", f"文件不存在: {wav}")
    if not (0.5 <= a.speed <= 2.0):
        die("BAD_SPEED", "--speed 需在 0.5–2.0 之间（超出请分两次）")
    if a.pause <= 0 or a.para_pause <= 0:
        die("BAD_PAUSE", "--pause / --para-pause 必须 > 0")

    src = Path(a.src) if a.src else None
    timing = {}
    if src and (src / "timing.json").exists():
        timing = json.loads((src / "timing.json").read_text(encoding="utf-8"))

    sr, ch, samples = read_wav(wav)
    dur = len(samples) / ch / sr
    silences = detect_silences(samples, sr, ch, a.silence_db, a.min_silence)
    cuts = plan_cuts(silences, para_boundaries(timing), a.pause, a.para_pause)
    saved = sum((b - s) - k for s, b, k in cuts)
    out_dur = (dur - saved) / a.speed

    out = Path(a.out) if a.out else wav.with_name(wav.stem + "_reworked.wav")
    print(f"voice: {dur:.2f}s -> {out_dur:.2f}s | pauses cut {len(cuts)} (saved {saved:.2f}s) | speed x{a.speed:.2f} | loudnorm I={a.lufs} TP={a.tp}")
    if src and not timing:
        print("note: src 里没有 timing.json，所有停顿按普通停顿处理")
    if a.dry_run:
        print("dry-run: 未写任何文件")
        return

    ff = find_ffmpeg(a.ffmpeg)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="audio-rework-") as td:
        trimmed = Path(td) / "trimmed.wav"
        tmp_out = Path(td) / "out.wav"
        write_trimmed(trimmed, samples, sr, ch, cuts)
        flt = f"{atempo_chain(a.speed)},loudnorm=I={a.lufs}:TP={a.tp}:LRA={a.lra}"
        r = subprocess.run([ff, "-y", "-v", "error", "-i", str(trimmed), "-filter:a", flt,
                            "-ac", str(ch), "-ar", str(sr), "-c:a", "pcm_s16le", str(tmp_out)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0 or not tmp_out.exists():
            die("FFMPEG_FAILED", (r.stderr or r.stdout or "").strip()[:400])
        if out.resolve() == wav.resolve():
            backup_once(wav)
        shutil.copyfile(tmp_out, out)
    print(f"wav: {out}")

    f = lambda t: warp_time(t, cuts) / a.speed
    if src and src.is_dir():
        updated = apply_src(src, f)
        if updated:
            print("timings: " + ", ".join(updated) + f"  (updated in {src}; 原文件已备份为 *.bak)")
            print("next: 按新 timing.json 同步场景锚点（SHOTS / at(...) / Root.tsx 时长）→ npx tsc --noEmit → 重渲染")
        else:
            print("timings: src 里没找到 timing.json / cues.json / *.srt，未改时间轴")
    else:
        print("timings: 未传 --src，时间轴文件未改（传 talkcraft/remotion/src 可自动重排）")


if __name__ == "__main__":
    main()
