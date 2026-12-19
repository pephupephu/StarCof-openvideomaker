#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""faster-whisper -> SRT（由 sop.py voice 调用，stdout 只输出一行摘要）"""
import argparse
import os


def fmt(t):
    if t < 0:
        t = 0
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default="zh")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--compute", default="")
    a = ap.parse_args()
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from faster_whisper import WhisperModel

    device, ct = a.device, a.compute
    if device == "auto":
        try:
            import torch

            device = "cuda" if torch.cuda.is_available() else "cpu"
        except Exception:
            device = "cpu"
    if not ct:
        ct = "float16" if device == "cuda" else "int8"
    model = WhisperModel(a.model, device=device, compute_type=ct)
    segments, _info = model.transcribe(a.audio, language=(a.lang or None), vad_filter=True, beam_size=5)
    cues = []
    for seg in segments:
        text = (seg.text or "").strip()
        if text:
            cues.append((seg.start, seg.end, text))
    with open(a.out, "w", encoding="utf-8") as f:
        for i, (s, e, text) in enumerate(cues, 1):
            f.write(f"{i}\n{fmt(s)} --> {fmt(e)}\n{text}\n\n")
    print(f"cues={len(cues)} end={(cues[-1][1] if cues else 0):.1f}s")


if __name__ == "__main__":
    main()
