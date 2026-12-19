#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VoiceStudio 本地 REST (localhost:3900) 声音克隆适配器，供 sop.py voice 调用。

流程：用参考音频创建/复用一个 clone profile → POST /v1/audio/speech 合成 wav。
只用标准库；stdout 仅一行摘要，错误给一行 ERR。
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
MIME = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".flac": "audio/flac", ".ogg": "audio/ogg"}


def die(code, msg):
    sys.stdout.write(f"ERR {code}: {msg}\n")
    sys.exit(2)


def request(req, timeout=60):
    try:
        return OPENER.open(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:400]
        die("VS_HTTP", f"{e.code} {req.full_url}: {body}")
    except urllib.error.URLError as e:
        die("VS_OFFLINE", f"连不上 VoiceStudio ({e.reason})，先启动 VoiceStudio 桌面端/后端 (localhost:3900)")


def get_json(url):
    with request(urllib.request.Request(url), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def find_ffmpeg():
    try:
        cfg = json.loads((Path(__file__).resolve().parent.parent / "config.json").read_text(encoding="utf-8-sig"))
        if cfg.get("ffmpeg") and Path(cfg["ffmpeg"]).exists():
            return cfg["ffmpeg"]
    except Exception:
        pass
    return shutil.which("ffmpeg")


def trim_ref(ref, ref_bytes):
    """VoiceStudio/OmniVoice 对 >20s 参考音频报 clone_ref_too_long；统一裁成 9s 单声道 wav。"""
    exe = find_ffmpeg()
    if not exe:
        return ref.suffix.lower(), ref_bytes
    tmp = Path(tempfile.mkdtemp(prefix="mra-ref-")) / "ref.wav"
    r = subprocess.run(
        [exe, "-y", "-v", "error", "-i", str(ref), "-t", "9", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(tmp)],
        capture_output=True, timeout=60,
    )
    if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size < 1000:
        return ref.suffix.lower(), ref_bytes
    return ".wav", tmp.read_bytes()


def multipart(fields, files):
    boundary = "----mra" + uuid.uuid4().hex
    chunks = []
    for k, v in fields.items():
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
    for k, (filename, ctype, data) in files.items():
        chunks.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{filename}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n".encode("utf-8") + data + b"\r\n"
        )
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", default="http://127.0.0.1:3900")
    ap.add_argument("--engine", default="omnivoice")
    ap.add_argument("--profile-name", default="model-review-agent")
    ap.add_argument("--ref-text", default="")
    ap.add_argument("--language", default="Auto")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--timeout", type=int, default=1200)
    a = ap.parse_args()

    ref = Path(a.ref)
    if not ref.exists():
        die("REF_MISSING", f"参考音频不存在: {ref}")
    ref_bytes = ref.read_bytes()
    if len(ref_bytes) < 1000:
        die("REF_TOO_SHORT", f"参考音频只有 {len(ref_bytes)} 字节，无法克隆")
    text = Path(a.script).read_text(encoding="utf-8-sig").strip()
    if not text:
        die("EMPTY_SCRIPT", f"空脚本: {a.script}")
    # shortcut: 单次请求，依赖 VoiceStudio input 上限 4096 字；超长稿再改分段合成
    if len(text) > 3500:
        die("SCRIPT_TOO_LONG", f"脚本 {len(text)} 字超过单次合成上限，先在 sop 里分段")

    ref_ext, ref_bytes = trim_ref(ref, ref_bytes)
    tag = hashlib.sha1(ref_bytes).hexdigest()[:8]
    pname = f"{a.profile_name}-{tag}"

    profiles = get_json(a.base + "/profiles")
    prof = next((p for p in profiles if p.get("name") == pname and p.get("kind") == "clone"), None)
    if not prof:
        fields = {"name": pname, "kind": "clone", "language": a.language, "instruct": ""}
        if a.ref_text:  # 空 ref_text 也要省略字段，否则后端按“已提供 0 字转写”校验并拒绝 >20s 参考
            fields["ref_text"] = a.ref_text
        body, ctype = multipart(
            fields,
            {"ref_audio": (f"ref{ref_ext}", MIME.get(ref_ext, "application/octet-stream"), ref_bytes)},
        )
        req = urllib.request.Request(a.base + "/profiles", data=body, headers={"Content-Type": ctype}, method="POST")
        with request(req, timeout=120) as r:
            prof = json.loads(r.read().decode("utf-8"))
    pid = prof.get("id")
    if not pid:
        die("VS_PROFILE", f"创建 profile 失败: {str(prof)[:200]}")

    payload = json.dumps({
        "model": a.engine, "voice": pid, "input": text, "response_format": "wav",
        **({"speed": a.speed} if a.speed != 1.0 else {}),
    }).encode("utf-8")
    req = urllib.request.Request(a.base + "/v1/audio/speech", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with request(req, timeout=a.timeout) as r:
        data = r.read()
    if len(data) < 1000:
        die("VS_EMPTY", f"合成结果过小 ({len(data)} 字节): {data[:200]!r}")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"voicestudio engine={a.engine} profile={pid} bytes={len(data)}")


if __name__ == "__main__":
    main()
