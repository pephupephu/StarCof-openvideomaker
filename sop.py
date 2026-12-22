#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""StarCof OpenVideoMaker v2.2 — 任意主题视频流水线编排器（省 token）。

通用流程：init 主题 → 写口播稿 → S1 用户确认台词 → 搜集素材（截图/yt-dlp/用户上传）
→ A1 用户确认素材 → 克隆配音+字幕 → D1 素材门禁 → D2 首镜确认 → 渲全片 → D3 BGM 确认 → 混音 → 交付。
模型测评预设（可选）：intel → new → benchmark（真实数据）→ brief → 其余流程相同。
脚本负责确定性工作（抓取/解析/门禁/混音/打包/日志落盘），
Agent 只负责：深度思考选题、写自然口播稿、搜集素材、向用户确认 S1/A1/D1/D2/D3、转交重活给渲染子代理。
stdout 输出有上限（每条截断 + 最多 24 行），重输出全部进 runs/<id>/logs/。
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"
STATE = Path(os.environ.get("MR_STATE_DIR") or (ROOT / "state"))
DELIVERY = Path(os.environ.get("MR_DELIVERY_DIR") or (ROOT / "delivery"))
DATA = STATE / "data"
RUNS = STATE / "runs"
DATA.mkdir(parents=True, exist_ok=True)
RUNS.mkdir(parents=True, exist_ok=True)

AIHOT_UA = "aihot-api/2.0.0 aihot-actor/00000000-0000-4000-8000-000000000001"
RADAR = "https://fm.ggball.top"

DEFAULTS = {
    "python": "",
    "ffmpeg": "",
    "yt_dlp": "",
    "voice_ref_wav": "",
    "tts_cmd": [],
    "subtitle_model": "small",
    "subtitle_lang": "zh",
    "footage_root": "",
    "lensflow_cmd": [],
    "lensflow_cwd": "",
    "lensflow_candidates_json": "",
    "talkcraft_skill": str(Path.home() / ".config" / "opencode" / "skills" / "video-talkcraft"),
}

REQUIRED_DELIVERY = [
    "trigger.json", "script.txt", "script_review.json", "assets.json", "asset_review.json",
    "voiceover.wav", "subtitles.srt", "selected_shots.json",
    "talkcraft_output.mp4", "bgm.mp3", "final_montage.mp4", "timeline.otio",
]

ASSET_KINDS = {
    **dict.fromkeys((".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg"), "image"),
    **dict.fromkeys((".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"), "video"),
    **dict.fromkeys((".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac"), "audio"),
}


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------- 基础工具 ----------
def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_cfg():
    c = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        c.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig")))
    return c


def rj(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def wj(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def say(lines):
    if isinstance(lines, str):
        lines = [lines]
    for ln in lines[:24]:
        sys.stdout.write(str(ln)[:240] + "\n")


def die(code, msg, tail_lines=None):
    say(f"ERR {code}: {msg}")
    for ln in (tail_lines or [])[-6:]:
        say("  " + str(ln)[:200])
    sys.exit(2)


def _sys_proxy():
    """Windows 系统代理（v2rayN 等）对 urllib 不自动生效，手动读取注册表。"""
    for k in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        if os.environ.get(k):
            return os.environ[k]
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as key:
            if winreg.QueryValueEx(key, "ProxyEnable")[0]:
                srv = winreg.QueryValueEx(key, "ProxyServer")[0]
                if srv:
                    return srv if "://" in srv else "http://" + srv
    except Exception:
        pass
    return ""


def http_json(url, headers=None, timeout=30):
    req = urllib.request.Request(
        url, headers={"User-Agent": "curl/8", "Accept-Encoding": "gzip", **(headers or {})}
    )
    proxy = _sys_proxy()
    last_err = None
    for p in ([proxy, None] if proxy else [None]):
        handler = urllib.request.ProxyHandler({"http": p, "https": p} if p else {})
        opener = urllib.request.build_opener(handler)
        try:
            with opener.open(req, timeout=timeout) as r:
                body = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                return json.loads(body.decode("utf-8"))
        except Exception as e:
            last_err = e
    raise last_err


def tail(path, n=8):
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        return [ln for ln in lines if ln.strip()][-n:]
    except Exception:
        return []


def run_logged(args, cwd, log_path, timeout=3600):
    """跑外部命令：stdout/stderr 全进日志，返回 (rc, 日志尾 8 行)。"""
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8", errors="replace") as lf:
        lf.write("$ " + " ".join(map(str, args)) + "\n")
        lf.flush()
        try:
            rc = subprocess.run(
                [str(a) for a in args], cwd=str(cwd), stdout=lf, stderr=subprocess.STDOUT, timeout=timeout
            ).returncode
        except FileNotFoundError as e:
            lf.write(f"\n{type(e).__name__}: {e}\n")
            rc = 127
        except subprocess.TimeoutExpired:
            lf.write("\nTIMEOUT\n")
            rc = 124
    return rc, tail(log_path, 8)


def _parse_loudnorm(text):
    """从 ffmpeg loudnorm 量测输出里取 measured_* JSON；取不到返回 None（调用方退回单遍）。"""
    ms = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", text)
    if not ms:
        return None
    try:
        d = json.loads(ms[-1])
        keys = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
        if any(d.get(k) in (None, "", "-inf") for k in keys):
            return None
        return d
    except Exception:
        return None


def probe_duration(path, cfg):
    ff = Path(cfg.get("ffmpeg") or "")
    exe = None
    if ff.name.lower().startswith("ffmpeg"):
        cand = ff.with_name("ffprobe" + ff.suffix)
        if cand.exists():
            exe = str(cand)
    if not exe:
        exe = shutil.which("ffprobe")
    if not exe or not Path(path).exists():
        return ""
    try:
        r = subprocess.run(
            [exe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, timeout=30,
        )
        return f"{float(r.stdout.strip()):.1f}s"
    except Exception:
        return ""


def slugify(name):
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:32].strip("-")
    return s or "model"


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", str(s).lower())


def run_dir(rid):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", str(rid)):
        die("BAD_RUN", "非法 run id")
    return RUNS / rid


def load_state(rid):
    st = rj(run_dir(rid) / "state.json")
    if not st:
        die("RUN_NOT_FOUND", f"没有 run: {rid}（sop.py status 看列表）")
    return st


def save_state(st):
    st["updatedAt"] = now()
    wj(run_dir(st["runId"]) / "state.json", st)


def next_step(st):
    rid = st["runId"]
    rd = run_dir(rid)
    g = st.get("gates", {})
    if st.get("kind") == "model-review" and not (rd / "benchmark.json").exists():
        return f"sop.py benchmark {rid}"
    if not (rd / "script.txt").exists():
        return f"write {rd / 'script.txt'} → 用户确认台词 → sop.py approve {rid} s1 --note \"用户确认台词\""
    if g.get("s1") != "approved":
        return f"给用户确认口播稿 → sop.py approve {rid} s1 --note \"用户确认台词\""
    if g.get("a1") != "approved":
        if not (rd / "assets.json").exists():
            return f"搜集素材(截图/yt-dlp/用户上传 assets/inbox) → sop.py assets {rid} → 用户确认 → sop.py approve {rid} a1 --note \"用户确认素材\""
        return f"给用户确认素材清单 → sop.py approve {rid} a1 --note \"用户确认素材\""
    if not (rd / "voiceover.wav").exists() or not (rd / "subtitles.srt").exists():
        return f"sop.py voice {rid}"
    if g.get("d1") == "pending":
        return f"sop.py lensflow {rid}"
    if g.get("d2") != "approved":
        return f"talkcraft首镜 → sop.py approve {rid} d2 --preview <file>"
    if not (rd / "talkcraft_output.mp4").exists():
        return f"talkcraft全片 → sop.py done {rid} d2 --file <mp4>"
    if not (rd / "bgm.mp3").exists():
        return f"sop.py bgm {rid} <bgm路径>"
    if g.get("d3") != "approved":
        return f"sop.py approve {rid} d3"
    if not (rd / "final_montage.mp4").exists() or not (rd / "timeline.otio").exists():
        return f"sop.py montage {rid}"
    if not st.get("delivered"):
        return f"sop.py deliver {rid}"
    return "done (delivered)"


def num(x, digits=0, unit=""):
    if x is None:
        return "n/a"
    try:
        return f"{float(x):.{digits}f}{unit}"
    except Exception:
        return "n/a"


# ---------- setup ----------
SETUP_LINKS = {
    "python": "https://www.python.org/downloads/",
    "ffmpeg": "https://ffmpeg.org/download.html",
    "ytdlp": "https://github.com/yt-dlp/yt-dlp",
    "voicestudio": "https://github.com/debpalash/VoiceStudio",
    "shotcraft": "https://github.com/Vincentwei1021/video-shotcraft",
    "talkcraft": "https://github.com/Vincentwei1021/video-talkcraft",
    "node": "https://nodejs.org/",
}


def _ask_path(label, default="", required=False, hint="", non_interactive=False):
    if non_interactive:
        return default
    while True:
        sys.stdout.write(f"{label}" + (f" [{default}]" if default else "") + ": ")
        sys.stdout.flush()
        try:
            v = input().strip()
        except EOFError:
            v = ""
        v = v or default
        if not v:
            if required:
                say("  必填。" + (f" 安装/下载：{hint}" if hint else ""))
                continue
            return ""
        p = Path(os.path.expandvars(os.path.expanduser(v)))
        if p.exists() or shutil.which(v):
            return str(p) if p.exists() else v
        say(f"  未找到：{v}")
        if hint:
            say(f"  安装/下载：{hint}")
        sys.stdout.write("  仍然使用这个路径？[y/N]: ")
        sys.stdout.flush()
        try:
            if input().strip().lower() in ("y", "yes"):
                return v
        except EOFError:
            return v


def cmd_setup(a):
    cfg = load_cfg()
    ni = bool(a.non_interactive)
    say(["SETUP 配置向导（直接回车用默认值）",
         "缺依赖时的下载地址：Python " + SETUP_LINKS["python"] + " | ffmpeg " + SETUP_LINKS["ffmpeg"]])

    py_default = a.python or cfg.get("python") or shutil.which("python") or sys.executable
    py = _ask_path("Python（装 faster-whisper 的那个解释器）", py_default, True, SETUP_LINKS["python"], ni)
    ff_default = a.ffmpeg or cfg.get("ffmpeg") or shutil.which("ffmpeg") or ""
    ff = _ask_path("ffmpeg 可执行文件", ff_default, True, SETUP_LINKS["ffmpeg"], ni)
    ref = _ask_path("参考音频（10–30 秒干净人声）", a.ref or cfg.get("voice_ref_wav") or "", True,
                    "录制一段本人授权的声音，或使用已有 wav/mp3", ni)
    yt_default = a.yt_dlp or cfg.get("yt_dlp") or shutil.which("yt-dlp") or shutil.which("yt-dlp.exe") or ""
    yt = _ask_path("yt-dlp 可执行文件（可选，下载视频素材用）", yt_default, False, SETUP_LINKS["ytdlp"], ni)
    skill_default = a.talkcraft_skill or cfg.get("talkcraft_skill") or str(Path.home() / ".config" / "opencode" / "skills" / "video-talkcraft")
    skill = _ask_path("video-talkcraft skill 目录（可选）", skill_default, False, SETUP_LINKS["talkcraft"], ni)

    tts_py = a.tts_python or py
    for label, val in (("python", py), ("ffmpeg", ff), ("voice_ref_wav", ref)):
        if not val or not (Path(val).exists() or shutil.which(val)):
            die("SETUP_PATH", f"{label} 不存在：{val or '(空)'}；请重新运行 sop.py setup 并给出有效路径")
    cfg.update({
        "python": py,
        "ffmpeg": ff,
        "yt_dlp": yt,
        "voice_ref_wav": ref,
        "tts_cmd": [tts_py, str(ROOT / "tools" / "tts_voicestudio.py"), "--ref", "{ref}", "--script", "{script}", "--out", "{out}"],
        "talkcraft_skill": skill,
    })
    wj(CONFIG_PATH, cfg)
    say([f"config.json 已写入 {CONFIG_PATH}",
         "下一步：pip install faster-whisper（用上面选的 Python），启动 VoiceStudio，然后 sop.py doctor",
         "VoiceStudio: " + SETUP_LINKS["voicestudio"] + " | Node.js: " + SETUP_LINKS["node"]])


# ---------- doctor ----------
def cmd_doctor(_a):
    cfg = load_cfg()
    py = cfg["python"]
    lines = []

    def mark(ok, label, detail=""):
        lines.append(("OK   " if ok else "MISS ") + label + (f" — {detail}" if detail and not ok else ""))

    def has_mods(mods, exe=None):
        code = "import importlib.util as u,sys; sys.exit(0 if all(u.find_spec(m) for m in sys.argv[1:]) else 1)"
        try:
            return subprocess.run([str(exe or py), "-c", code, *mods], capture_output=True, timeout=90).returncode == 0
        except Exception:
            return False

    mark(bool(py) and (Path(py).exists() or bool(shutil.which(py))), f"python: {py or '(未配置)'}",
         "运行 sop.py setup 选择 Python；下载 https://www.python.org/downloads/")
    ff = Path(cfg["ffmpeg"]) if cfg["ffmpeg"] else None
    mark(bool(ff) and (ff.exists() or bool(shutil.which(cfg["ffmpeg"]))), f"ffmpeg: {cfg['ffmpeg'] or '(未配置)'}",
         "运行 sop.py setup 选择 ffmpeg；下载 https://ffmpeg.org/download.html")
    mark(bool(py) and (Path(py).exists() or bool(shutil.which(py))) and has_mods(["faster_whisper"]), "faster-whisper 字幕 (cfg.python)",
         f"用 {py or 'python'} -m pip install faster-whisper")
    yt = cfg.get("yt_dlp") or shutil.which("yt-dlp") or shutil.which("yt-dlp.exe") or ""
    mark(bool(yt) and (Path(yt).exists() or bool(shutil.which(yt))), f"yt-dlp 素材下载（可选）: {yt or '(未安装)'}",
         "下载 https://github.com/yt-dlp/yt-dlp（或 pip install yt-dlp）")
    mark(bool(shutil.which("node")), "Node.js（Remotion 渲染需要）", "下载 https://nodejs.org/")
    vs_ok = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:3900/health", timeout=2) as r:
            vs_ok = r.status == 200
    except Exception:
        pass
    mark(vs_ok, "VoiceStudio 后端 http://127.0.0.1:3900", "启动 VoiceStudio：https://github.com/debpalash/VoiceStudio")
    ref = cfg.get("voice_ref_wav") or os.environ.get("USER_VOICE_WAV", "")
    mark(bool(ref) and Path(ref).exists(), "参考音频 voice_ref_wav", "sop.py setup 选择参考音频（10–30 秒干净人声）；缺失时 voice 拒绝执行，不使用默认音色")
    mark(bool(cfg.get("tts_cmd")), "克隆 TTS tts_cmd", "运行 sop.py setup 自动生成")
    mark(bool(cfg.get("talkcraft_skill")) and (Path(cfg["talkcraft_skill"]) / "SKILL.md").exists(), f"video-talkcraft: {cfg.get('talkcraft_skill') or '(未配置)'}",
         "git clone https://github.com/Vincentwei1021/video-talkcraft 后运行 sop.py setup 选择目录")
    fr = cfg.get("footage_root") or ""
    if fr:
        mark(Path(fr).exists(), f"素材库 footage_root: {fr}")
        mark(bool(cfg.get("lensflow_cmd")), "LensFlow 命令 lensflow_cmd", "有素材库时必须配置")
    else:
        lines.append("INFO 未配置 footage_root → D1 自动跳过")
    say(["DOCTOR"] + lines)


def cmd_init(a):
    title = str(a.title).strip()
    if not title:
        die("BAD_TITLE", "需要主题/标题")
    slug = slugify(a.slug or title)
    if slug == "model":
        slug = "video"
    rid = f"{slug}-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    rd = run_dir(rid)
    (rd / "logs").mkdir(parents=True, exist_ok=True)
    wj(rd / "trigger.json", {
        "runId": rid, "createdAt": now(), "sop": "StarCof OpenVideoMaker v2.2",
        "kind": "generic", "title": title, "sourceUrl": a.source or "",
    })
    save_state({
        "runId": rid, "createdAt": now(), "kind": "generic", "title": title,
        "gates": {"s1": "pending", "a1": "pending", "d1": "pending", "d2": "pending", "d3": "pending"},
        "artifacts": {}, "delivered": False,
    })
    say([f"run {rid}", f"topic {title}",
         f"next: write {rd / 'script.txt'} → 给用户确认台词 → sop.py approve {rid} s1 --note \"用户确认台词\""])


# ---------- 情报 ----------
def cmd_intel(a):
    ts = now()
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=a.hours)
    errors = []
    aihot, hf1, hf2 = None, None, None
    try:
        aihot = http_json(
            "https://aihot.news/api/v1/items?mode=selected&window=24h&limit=20&category=ai-models",
            headers={"User-Agent": AIHOT_UA},
        )
    except Exception as e:
        errors.append(f"aihot: {e}")
    try:
        hf1 = http_json("https://huggingface.co/api/models?filter=text-generation&sort=createdAt&direction=-1&limit=30")
    except Exception as e:
        errors.append(f"hf1: {e}")
    try:
        hf2 = http_json("https://huggingface.co/api/models?filter=image-text-to-text&sort=createdAt&direction=-1&limit=15")
    except Exception as e:
        errors.append(f"hf2: {e}")

    def parse_iso(s):
        try:
            return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        except Exception:
            return None

    cands, seen = [], set()

    def add(c):
        key = norm(c["name"])
        if not key or key in seen:
            return
        seen.add(key)
        c["idx"] = len(cands) + 1
        cands.append(c)

    for it in (aihot or {}).get("items", []):
        links = it.get("links") or {}
        add({
            "name": str(it.get("title") or "")[:120],
            "source": "aihot",
            "publishedAt": it.get("publishedAt"),
            "url": links.get("original") or links.get("aihot") or "",
            "summary": str(it.get("summary") or "")[:300],
        })
    hf_rows = {}
    for m in (hf1 or []) + (hf2 or []):
        mid = m.get("id")
        if not mid:
            continue
        c = parse_iso(m.get("createdAt"))
        if not c or c < cutoff:
            continue
        hf_rows[mid] = (
            int(m.get("likes") or 0) + int(m.get("downloads") or 0) / 100.0,
            int(m.get("likes") or 0), int(m.get("downloads") or 0), m,
        )
    room = max(0, a.limit - len(cands))
    authors = {}
    for _score, likes, dls, m in sorted(hf_rows.values(), key=lambda t: t[0], reverse=True):
        if room <= 0:
            break
        author = str(m.get("id", "")).split("/")[0]
        if authors.get(author, 0) >= 2:
            continue
        authors[author] = authors.get(author, 0) + 1
        room -= 1
        add({
            "name": m.get("id"),
            "source": "hf",
            "publishedAt": m.get("createdAt"),
            "url": "https://huggingface.co/" + m.get("id", ""),
            "likes": likes,
            "downloads": dls,
        })

    if not cands:
        die("INTEL_FAILED", "两个来源都没拿到候选: " + "; ".join(errors)[:180])

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    wj(DATA / f"intel-{stamp}.json", {"generatedAt": ts, "aihot": aihot, "hf_text_gen": hf1, "hf_vlm": hf2})
    wj(DATA / "candidates.json", {"generatedAt": ts, "hours": a.hours, "candidates": cands[:a.limit]})

    out = [f"INTEL {ts} | aihot {(aihot or {}).get('items', []) and len(aihot.get('items', [])) or 0} + hf rows {len(hf_rows)} | show {min(len(cands), a.limit)} (hours={a.hours})"]
    for c in cands[:a.limit]:
        when = str(c.get("publishedAt") or "")[:16].replace("T", " ")
        if c["source"] == "hf":
            out.append(f"{c['idx']} [hf] {c['name']} | ♥{c['likes']} ⬇{c['downloads']} | {when}")
        else:
            out.append(f"{c['idx']} [aihot] {c['name'][:70]} | {when}")
    if errors:
        out.append("WARN " + "; ".join(errors)[:180])
    out.append("next: sop.py new <编号>（把候选原样给用户选，不展开 summary）")
    say(out)


def cmd_new(a):
    data = rj(DATA / "candidates.json")
    if not data:
        die("NO_CANDIDATES", "先运行 sop.py intel")
    cands = data.get("candidates", [])
    if not (1 <= a.index <= len(cands)):
        die("BAD_INDEX", f"编号范围 1..{len(cands)}")
    c = dict(cands[a.index - 1])
    c.pop("idx", None)
    rid = f"{slugify(c['name'])}-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    rd = run_dir(rid)
    (rd / "logs").mkdir(parents=True, exist_ok=True)
    wj(rd / "trigger.json", {
        "runId": rid, "createdAt": now(), "sop": "StarCof OpenVideoMaker v2.2",
        "kind": "model-review", "model": c, "intelGeneratedAt": data.get("generatedAt"),
    })
    save_state({
        "runId": rid, "createdAt": now(), "kind": "model-review", "model": c["name"],
        "gates": {"s1": "pending", "a1": "pending", "d1": "pending", "d2": "pending", "d3": "pending"},
        "artifacts": {}, "delivered": False,
    })
    say([f"run {rid}", f"model {c['name']} ({c['source']}, {c.get('publishedAt', '')})", f"next: sop.py benchmark {rid}"])


def cmd_radar(a):
    try:
        d = http_json(RADAR + "/api/results")
    except Exception as e:
        die("RADAR_FAILED", str(e))
    rows = []
    for p in d.get("providers", []):
        for m in p.get("models", []):
            label = f"{p.get('id')}/{m.get('id')}"
            if not a.grep or a.grep.lower() in label.lower():
                rows.append(f"{label} | {m.get('availability', '?')} | ttft {num(m.get('ttftMs'), 0, 'ms')} | {num(m.get('tokensPerSec'), 1, ' tok/s')}")
    say([f"RADAR updated {d.get('updatedAt', '?')} | matched {len(rows)}"] + rows[:a.limit] + (["..."] if len(rows) > a.limit else []))


# ---------- 实测基准 ----------
def cmd_benchmark(a):
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    trig = rj(rd / "trigger.json") or {}
    name = str((trig.get("model") or {}).get("name") or st.get("model") or "")
    try:
        res = http_json(RADAR + "/api/results")
        tr = http_json(RADAR + "/api/trends")
    except Exception as e:
        die("RADAR_FAILED", str(e))
    fetched = now()
    base = norm(name.split("/")[-1])
    full = norm(name)
    stats_by = {(s.get("providerId"), s.get("modelId")): s for s in tr.get("modelStats", [])}
    samples = tr.get("samples", [])
    matches = []
    for p in res.get("providers", []):
        for m in p.get("models", []):
            mid = str(m.get("id") or "")
            midn = norm(mid)
            if a.match:
                ok = a.match.lower() in mid.lower() or a.match.lower() in str(p.get("id", "")).lower()
            else:
                ok = bool(midn) and ((base and base in midn) or (full and full in midn))
            if not ok:
                continue
            key = (p.get("id"), mid)
            s = stats_by.get(key) or {}
            smps = [x for x in samples if x.get("providerId") == p.get("id") and x.get("modelId") == mid]
            smps.sort(key=lambda x: str(x.get("checkedAt", "")), reverse=True)
            matches.append({
                "providerId": p.get("id"), "providerName": p.get("name"), "modelId": mid,
                "availability": m.get("availability"), "freeStatus": m.get("freeStatus"),
                "latencyMs": m.get("latencyMs"), "ttftMs": m.get("ttftMs"), "tokensPerSec": m.get("tokensPerSec"),
                "stats": {k: s.get(k) for k in ("sampleCount", "successCount", "successRate", "lastCheckedAt", "current", "avg", "median", "p95")} if s else None,
                "recentSamples": [{k: x.get(k) for k in ("checkedAt", "status", "ttftMs", "tokensPerSec", "latencyMs")} for x in smps[:5]],
            })
    if not matches:
        die("BENCHMARK_NOT_FOUND", f"free-model-radar 无 '{name}' 匹配实测；不伪造。先 `sop.py radar <关键词>` 找 modelId，再 `sop.py benchmark {rid} --match <子串>`")
    ev = rd / "evidence"
    ev.mkdir(exist_ok=True)
    wj(ev / "free-model-radar-results.json", {"fetchedAt": fetched, "source": RADAR + "/api/results", "data": res})
    wj(ev / "free-model-radar-trends.json", {"fetchedAt": fetched, "source": RADAR + "/api/trends", "data": tr})
    bench = {
        "runId": rid, "model": name, "fetchedAt": fetched,
        "source": {"name": "free-model-radar", "url": RADAR, "resultsUpdatedAt": res.get("updatedAt"), "trendsGeneratedAt": tr.get("generatedAt"), "rangeDays": tr.get("rangeDays")},
        "matches": matches,
        "evidence": ["evidence/free-model-radar-results.json", "evidence/free-model-radar-trends.json"],
    }
    wj(rd / "benchmark.json", bench)
    out = [f"benchmark.json saved | free-model-radar | fetched {fetched} | matches {len(matches)}"]
    for i, mm in enumerate(matches[:5], 1):
        s = mm.get("stats") or {}
        sr = s.get("successRate")
        sr_s = f"{sr * 100:.0f}%" if isinstance(sr, (int, float)) else "n/a"
        avg = s.get("avg") or {}
        out.append(f"{i}. {mm['providerId']} / {mm['modelId']} | success {sr_s} (n={s.get('sampleCount', '?')}) | ttft avg {num(avg.get('ttftMs'), 0, 'ms')} | {num(mm.get('tokensPerSec'), 0, ' tok/s')} | checked {s.get('lastCheckedAt') or 'n/a'}")
    if len(matches) > 5:
        out.append(f"... +{len(matches) - 5} more in benchmark.json")
    out.append(f"next: sop.py brief {rid}")
    say(out)


def cmd_brief(a):
    rid = a.run
    rd = run_dir(rid)
    st = load_state(rid)
    trig = rj(rd / "trigger.json") or {}
    b = rj(rd / "benchmark.json")
    if not b:
        die("NO_BENCHMARK", f"先运行 sop.py benchmark {rid}")
    m = trig.get("model") or {}
    mm = b["matches"][0]
    s = mm.get("stats") or {}
    avg = s.get("avg") or {}
    p95 = s.get("p95") or {}
    sr = s.get("successRate")
    sr_s = f"{sr * 100:.1f}%" if isinstance(sr, (int, float)) else "n/a"
    out = [
        f"MODEL {m.get('name')} | {m.get('source')} | published {m.get('publishedAt')}",
        f"TRIGGER {trig.get('createdAt')} | intel {trig.get('intelGeneratedAt')} | source_url {m.get('url')}",
        f"BENCH free-model-radar | {mm['providerId']}/{mm['modelId']} | updated {b['source'].get('resultsUpdatedAt')} | fetched {b.get('fetchedAt')}",
        f"STATS success {sr_s} (n={s.get('sampleCount', '?')}) | ttft avg {num(avg.get('ttftMs'), 0, 'ms')} p95 {num(p95.get('ttftMs'), 0, 'ms')} | tps avg {num(avg.get('tokensPerSec'), 1, ' tok/s')} | latency avg {num(avg.get('latencyMs'), 0, 'ms')}",
        f"CURRENT ttft {num(mm.get('ttftMs'), 0, 'ms')} tps {num(mm.get('tokensPerSec'), 1, ' tok/s')} latency {num(mm.get('latencyMs'), 0, 'ms')} | availability {mm.get('availability')} | lastChecked {s.get('lastCheckedAt')}",
    ]
    rs = mm.get("recentSamples") or []
    if rs:
        out.append("RECENT " + " ".join(f"{str(x.get('status'))[:4]}@{str(x.get('checkedAt', ''))[5:16]}" for x in rs[:5]))
    if len(b["matches"]) > 1:
        out.append(f"NOTE {len(b['matches'])} matches, brief 只展示第1个 ({mm['providerId']}/{mm['modelId']})")
    out.append(f"NEXT write {rd / 'script.txt'}（自然口语·40–80秒·只用以上真实数据·不编造）→ 给用户确认 → sop.py approve {rid} s1 --note \"用户确认台词\"")
    say(out)


# ---------- 配音 + 字幕 ----------
def cmd_voice(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    script = rd / "script.txt"
    if not script.exists() or script.stat().st_size < 20:
        die("NO_SCRIPT", f"先写 {script}（用 sop.py brief {rid} 的摘要，或自行撰写主题口播稿）")
    if st["gates"].get("s1") != "approved":
        die("GATE_LOCKED", f"台词未确认：先给用户确认 script.txt → sop.py approve {rid} s1 --note \"用户确认台词\"")
    sr = rj(rd / "script_review.json") or {}
    if sr.get("scriptSha256") != _sha(script):
        die("SCRIPT_CHANGED", f"script.txt 在 S1 确认后被修改：重新给用户确认 → sop.py approve {rid} s1 --note \"用户确认台词\"")
    ref = cfg.get("voice_ref_wav") or os.environ.get("USER_VOICE_WAV", "")
    if not ref or not Path(ref).exists():
        die("REF_AUDIO_MISSING", "未提供参考音频 (<USER_VOICE_WAV>)，不使用默认音色。在 config.json 填 voice_ref_wav")
    tpl = cfg.get("tts_cmd") or []
    if not tpl:
        die("TTS_NOT_CONFIGURED", "config.json 的 tts_cmd 为空：填 GPT-SoVITS/IndexTTS/VoxCPM 命令模板，占位符 {ref} {script} {out} {workdir}")
    out = rd / "voiceover.wav"
    fmt = {"ref": str(ref), "script": str(script), "out": str(out), "workdir": str(rd)}
    try:
        args = [str(x).format(**fmt) for x in tpl]
    except Exception as e:
        die("TTS_CMD_BAD", f"tts_cmd 模板错误: {e}")
    rc, tl = run_logged(args, rd, rd / "logs" / "tts.log", timeout=900)
    if rc != 0 or not out.exists() or out.stat().st_size < 1000:
        die("TTS_FAILED", f"rc={rc}; 见 runs/{rid}/logs/tts.log", tl)
    srt = rd / "subtitles.srt"
    py = cfg.get("python") or "python"
    rc, tl = run_logged(
        [py, str(ROOT / "subtitle.py"), "--audio", str(out), "--out", str(srt),
         "--model", cfg.get("subtitle_model", "small"), "--lang", cfg.get("subtitle_lang", "zh")],
        rd, rd / "logs" / "whisper.log", timeout=1800,
    )
    if rc != 0 or not srt.exists() or srt.stat().st_size < 10:
        die("SUBTITLE_FAILED", f"rc={rc}; 见 runs/{rid}/logs/whisper.log", tl)
    cues = sum(1 for ln in srt.read_text(encoding="utf-8", errors="replace").splitlines() if "-->" in ln)
    st.setdefault("artifacts", {}).update({"voiceover": "voiceover.wav", "subtitles": "subtitles.srt"})
    save_state(st)
    say([f"voiceover.wav {probe_duration(out, cfg)} | subtitles.srt {cues} cues | ref {Path(ref).name}", f"next: sop.py lensflow {rid}"])


# ---------- D1 LensFlow ----------
def cmd_lensflow(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    script = rd / "script.txt"
    if not script.exists():
        die("NO_SCRIPT", f"先写 {script}")
    if st["gates"].get("s1") != "approved" or st["gates"].get("a1") != "approved":
        die("GATE_LOCKED", "先完成 S1 台词确认 与 A1 素材确认")
    if st["gates"].get("d1") != "pending":
        die("GATE_DONE", f"D1 已是 {st['gates'].get('d1')}")
    root = cfg.get("footage_root") or ""
    if not root:
        wj(rd / "selected_shots.json", {"runId": rid, "skipped": True, "reason": "no local footage library configured", "at": now()})
        st["gates"]["d1"] = "skipped"
        save_state(st)
        say([f"D1 skipped (无本地素材库) | next: video-talkcraft 首镜 → sop.py approve {rid} d2 --preview <file>"])
        return
    if not Path(root).exists():
        die("FOOTAGE_MISSING", f"footage_root 不存在: {root}")
    tpl = cfg.get("lensflow_cmd") or []
    if not tpl:
        die("LENSFLOW_NOT_CONFIGURED", '有素材库但 config.lensflow_cmd 为空（例: ["powershell","-File","workflow.ps1","run","--root","{root}","--script","{script}","--variants","3"]）')
    cwd = Path(cfg.get("lensflow_cwd") or root)
    fmt = {"root": str(root), "script": str(script), "workdir": str(rd), "out": str(rd / "d1_candidates.json")}
    try:
        args = [str(x).format(**fmt) for x in tpl]
    except Exception as e:
        die("LENSFLOW_CMD_BAD", f"lensflow_cmd 模板错误: {e}")
    t0 = time.time()
    rc, tl = run_logged(args, cwd, rd / "logs" / "lensflow.log", timeout=1800)
    if rc != 0:
        die("LENSFLOW_FAILED", f"rc={rc}; 见 runs/{rid}/logs/lensflow.log", tl)
    path = None
    cj = cfg.get("lensflow_candidates_json") or ""
    if cj:
        pp = Path(str(cj).format(**fmt))
        if not pp.is_absolute():
            pp = cwd / pp
        if pp.exists():
            path = pp
    else:
        newest = [p for p in cwd.glob("**/*.json") if p.stat().st_mtime >= t0 - 2]
        newest.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        path = newest[0] if newest else None
    cands = []
    if path:
        raw = rj(path, {})
        if isinstance(raw, dict):
            for k in ("candidates", "shots", "results", "variants", "items"):
                if isinstance(raw.get(k), list):
                    raw = raw[k]
                    break
        if isinstance(raw, list):
            cands = raw
    if not cands:
        st["gates"]["d1"] = "pending_confirm"
        save_state(st)
        say([f"LENSFLOW 完成但未解析到候选列表 (看 runs/{rid}/logs/lensflow.log)",
             f'用户确认后: sop.py approve {rid} d1 --note "<用户确认说明>"'] + tl[-3:])
        return
    wj(rd / "d1_candidates.json", {"runId": rid, "at": now(), "candidates": cands})
    out = [f"D1 candidates {len(cands)} | 推给用户确认 → sop.py approve {rid} d1 --select 1,2"]
    for i, c in enumerate(cands[:8], 1):
        if isinstance(c, dict):
            label = c.get("file") or c.get("path") or c.get("shot") or c.get("title") or c.get("name") or str(c)
            extra = c.get("reason") or c.get("score") or c.get("start") or ""
            out.append(f"{i}. {str(label)[:80]}" + (f" | {str(extra)[:60]}" if str(extra) else ""))
        else:
            out.append(f"{i}. {str(c)[:100]}")
    if len(cands) > 8:
        out.append(f"... +{len(cands) - 8} more in d1_candidates.json")
    say(out)


# ---------- 素材清单 + 下载 ----------
def cmd_assets(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    assets_dir = rd / "assets"
    (assets_dir / "inbox").mkdir(parents=True, exist_ok=True)
    sources = rj(assets_dir / "sources.json", {}) or {}
    items = []
    for p in sorted(assets_dir.rglob("*")):
        if not p.is_file() or p.name.lower() == "sources.json":
            continue
        kind = ASSET_KINDS.get(p.suffix.lower())
        if not kind:
            continue
        rel = p.relative_to(rd).as_posix()
        entry = {"path": rel, "kind": kind, "bytes": p.stat().st_size}
        if kind in ("video", "audio"):
            dur = probe_duration(p, cfg)
            if dur:
                entry["duration"] = dur
        meta = sources.get(rel) or sources.get(p.name) or {}
        if isinstance(meta, dict):
            for k in ("source", "url", "license", "scene", "note"):
                if meta.get(k):
                    entry[k] = meta[k]
        items.append(entry)
    manifest = {"runId": rid, "generatedAt": now(), "count": len(items), "items": items}
    wj(rd / "assets.json", manifest)
    note = ""
    if st["gates"].get("a1") == "approved":
        ar = rj(rd / "asset_review.json") or {}
        if ar.get("assetsSha256") != _sha(rd / "assets.json"):
            st["gates"]["a1"] = "pending"
            save_state(st)
            note = " | 素材有变动，A1 需重新确认"
    out = [f"assets {len(items)} | manifest assets.json{note}"]
    for it in items[:12]:
        extra = it.get("duration") or f"{it['bytes'] / 1024:.0f}KB"
        src = f" | {it.get('source')}" if it.get("source") else ""
        out.append(f"- [{it['kind']}] {it['path']} | {extra}{src}")
    if len(items) > 12:
        out.append(f"... +{len(items) - 12} more in assets.json")
    out.append(f"next: 把清单给用户确认 → sop.py approve {rid} a1 --note \"用户确认素材\"")
    say(out)


def cmd_fetch(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    exe = cfg.get("yt_dlp") or shutil.which("yt-dlp") or shutil.which("yt-dlp.exe") or ""
    if not exe or not (Path(exe).exists() or shutil.which(exe)):
        die("YTDLP_MISSING", "未找到 yt-dlp；下载 https://github.com/yt-dlp/yt-dlp（或 pip install yt-dlp）后重跑 setup")
    dl = rd / "assets" / "downloads"
    dl.mkdir(parents=True, exist_ok=True)
    out_tpl = str(dl / (a.name or "%(title).80s [%(id)s].%(ext)s"))
    args = [exe, "--no-playlist", "-o", out_tpl]
    if a.audio_only:
        args += ["-x", "--audio-format", "mp3"]
    if a.max_height:
        args += ["-f", f"best[height<={a.max_height}]/best"]
    args.append(a.url)
    rc, tl = run_logged(args, rd, rd / "logs" / "ytdlp.log", timeout=1800)
    if rc != 0:
        die("YTDLP_FAILED", f"rc={rc}; 见 runs/{rid}/logs/ytdlp.log", tl)
    say([f"downloaded (yt-dlp) → assets/downloads/ | next: sop.py assets {rid}"])


# ---------- 人工门禁确认 ----------
def cmd_approve(a):
    rid = a.run
    st = load_state(rid)
    rd = run_dir(rid)
    gates = st["gates"]
    gate = a.gate.lower()
    note = (a.note or "").strip()
    if gate == "s1":
        script = rd / "script.txt"
        if not script.exists() or script.stat().st_size < 40:
            die("NO_SCRIPT", f"先写 {script}（完整口播稿）再给用户确认")
        sha = _sha(script)
        old = rj(rd / "script_review.json") or {}
        if gates.get("s1") == "approved" and old.get("scriptSha256") == sha:
            die("GATE_DONE", "S1 已确认且台词未变化")
        if not note:
            die("NEED_CONFIRMATION", '必须记录用户确认：sop.py approve <run> s1 --note "用户确认台词"')
        wj(rd / "script_review.json", {
            "runId": rid, "confirmedAt": now(), "note": note,
            "scriptSha256": sha, "chars": len(script.read_text(encoding="utf-8", errors="replace")),
        })
        gates["s1"] = "approved"
        save_state(st)
        say([f"S1 approved (台词已确认) | script_review.json written",
             f"next: 搜集素材（截图/yt-dlp/用户上传 assets/inbox）→ sop.py assets {rid} → 用户确认 → sop.py approve {rid} a1 --note \"用户确认素材\""])
        return
    if gate == "a1":
        manifest = rd / "assets.json"
        if not manifest.exists():
            die("NEED_ASSETS", f"先运行 sop.py assets {rid} 生成素材清单并给用户确认")
        sha = _sha(manifest)
        old = rj(rd / "asset_review.json") or {}
        if gates.get("a1") == "approved" and old.get("assetsSha256") == sha:
            die("GATE_DONE", "A1 已确认且素材清单未变化")
        if not note:
            die("NEED_CONFIRMATION", '必须记录用户确认：sop.py approve <run> a1 --note "用户确认素材"')
        wj(rd / "asset_review.json", {
            "runId": rid, "confirmedAt": now(), "note": note, "assetsSha256": sha,
        })
        gates["a1"] = "approved"
        save_state(st)
        say([f"A1 approved (素材已确认) | asset_review.json written", f"next: sop.py voice {rid}"])
        return
    if gate == "d1":
        if gates.get("s1") != "approved" or gates.get("a1") != "approved":
            die("GATE_LOCKED", "先完成 S1 台词确认 与 A1 素材确认")
        if gates.get("d1") != "pending":
            die("GATE_NOT_PENDING", f"D1={gates.get('d1')}")
        cands = (rj(rd / "d1_candidates.json") or {}).get("candidates") or []
        if a.select and cands:
            try:
                idxs = [int(x) for x in a.select.split(",") if x.strip()]
            except ValueError:
                die("BAD_SELECT", "格式: 1,3")
            if any(i < 1 or i > len(cands) for i in idxs):
                die("BAD_SELECT", f"范围 1..{len(cands)}")
            selected = []
            for i in idxs:
                c = cands[i - 1]
                selected.append({"idx": i, **c} if isinstance(c, dict) else {"idx": i, "value": c})
            wj(rd / "selected_shots.json", {"runId": rid, "confirmedAt": now(), "selected": selected})
        elif a.note:
            wj(rd / "selected_shots.json", {"runId": rid, "confirmedAt": now(), "note": a.note, "selected": []})
        else:
            die("NEED_CONFIRMATION", '必须有用户确认: --select 1,2（有候选时）或 --note "用户确认说明"')
        gates["d1"] = "approved"
        save_state(st)
        say([f"D1 approved | selected_shots.json written", f"next: video-talkcraft 首镜 → sop.py approve {rid} d2 --preview <file>"])
        return
    if gate == "d2":
        if gates.get("d2") == "approved":
            die("GATE_DONE", "D2 已确认")
        if gates.get("s1") != "approved" or gates.get("a1") != "approved":
            die("GATE_LOCKED", "先完成 S1 台词确认 与 A1 素材确认")
        sr = rj(rd / "script_review.json") or {}
        if not (rd / "script.txt").exists() or sr.get("scriptSha256") != _sha(rd / "script.txt"):
            die("SCRIPT_CHANGED", "script.txt 在 S1 确认后被修改：重新确认 → sop.py approve <run> s1 --note \"用户确认台词\"")
        ar = rj(rd / "asset_review.json") or {}
        if not (rd / "assets.json").exists() or ar.get("assetsSha256") != _sha(rd / "assets.json"):
            die("ASSETS_CHANGED", "assets.json 在 A1 确认后被修改：重新运行 sop.py assets <run> 并确认 a1")
        req = ["script.txt", "voiceover.wav", "subtitles.srt", "selected_shots.json"]
        if st.get("kind") == "model-review":
            req.insert(0, "benchmark.json")
        missing = [f for f in req if not (rd / f).exists()]
        if missing:
            die("PREREQ_MISSING", "缺少: " + ", ".join(missing))
        if not a.preview:
            die("NEED_PREVIEW", "首镜确认必须给 --preview <首镜预览文件>（用户已确认过的预览）")
        pv = Path(a.preview)
        if not pv.is_absolute():
            pv = rd / pv
        if not pv.exists():
            die("PREVIEW_MISSING", f"预览文件不存在: {pv}")
        wj(rd / "first_shot.json", {"runId": rid, "confirmedAt": now(), "preview": str(pv), "note": a.note or ""})
        gates["d2"] = "approved"
        save_state(st)
        say([f"D2 approved (首镜已确认) | first_shot.json written", f"渲全片 → sop.py done {rid} d2 --file <mp4>"])
        return
    if gate == "d3":
        if gates.get("d3") == "approved":
            die("GATE_DONE", "D3 已确认")
        if not (rd / "bgm.mp3").exists():
            die("NEED_BGM", f"先放 BGM 并经用户确认: sop.py bgm {rid} <path>")
        gates["d3"] = "approved"
        save_state(st)
        say([f"D3 approved (BGM 已确认) | next: sop.py montage {rid}"])
        return
    die("BAD_GATE", "gate 仅支持 s1|a1|d1|d2|d3")


def cmd_bgm(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    src = Path(a.path)
    if not src.exists():
        die("BGM_MISSING", f"文件不存在: {src}")
    shutil.copyfile(src, rd / "bgm.mp3")
    st.setdefault("artifacts", {})["bgm"] = "bgm.mp3"
    st["gates"]["d3"] = "pending"
    save_state(st)
    say([f"bgm.mp3 <- {src.name} ({probe_duration(rd / 'bgm.mp3', cfg) or str((rd / 'bgm.mp3').stat().st_size) + 'B'})",
         f"用户确认 BGM 后: sop.py approve {rid} d3"])


def cmd_done(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    if a.stage.lower() != "d2":
        die("BAD_STAGE", "done 仅支持 d2")
    if st["gates"].get("d2") != "approved":
        die("GATE_LOCKED", "D2 首镜未确认：先用户确认首镜再 sop.py approve <run> d2 --preview <file>")
    dst = rd / "talkcraft_output.mp4"
    if a.file:
        src = Path(a.file)
        if not src.is_absolute():
            src = rd / src
        if not src.exists():
            die("FILE_MISSING", f"{src}")
        if src.resolve() != dst.resolve():
            shutil.copyfile(src, dst)
    if not dst.exists() or dst.stat().st_size < 10000:
        die("FILE_MISSING", f"缺 {dst}（用 --file 指定 talkcraft 全片输出）")
    st.setdefault("artifacts", {})["talkcraft"] = "talkcraft_output.mp4"
    save_state(st)
    say([f"talkcraft_output.mp4 {probe_duration(dst, cfg)} OK", f"next: sop.py bgm {rid} <bgm路径>（用户确认 BGM 后 approve d3 → montage）"])


def _probe_media(path, cfg):
    """返回 (duration_seconds, fps) 或 None。"""
    ff = Path(cfg.get("ffmpeg") or "")
    exe = None
    if ff.name.lower().startswith("ffmpeg"):
        cand = ff.with_name("ffprobe" + ff.suffix)
        if cand.exists():
            exe = str(cand)
    if not exe:
        exe = shutil.which("ffprobe")
    if not exe or not Path(path).exists():
        return None
    try:
        r = subprocess.run(
            [exe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate:format=duration",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=30,
        )
        d = json.loads(r.stdout)
        dur = float(d["format"]["duration"])
        num, _, den = str(d["streams"][0].get("r_frame_rate") or "30/1").partition("/")
        fps = float(num) / float(den or 1)
        return dur, (fps if fps > 0 else 30.0)
    except Exception:
        return None


def build_otio(rd, frames, fps):
    rate = float(fps)

    def rt(v):
        return {"OTIO_SCHEMA": "RationalTime.1", "value": int(v), "rate": rate}

    def clip(name, fn):
        return {
            "OTIO_SCHEMA": "Clip.1", "name": name,
            "source_range": {"OTIO_SCHEMA": "TimeRange.1", "start_time": rt(0), "duration": rt(frames)},
            "media_reference": {
                "OTIO_SCHEMA": "ExternalReference.1",
                "target_url": "file:///" + str((rd / fn).resolve()).replace("\\", "/"),
                "available_range": None,
            },
            "metadata": {},
        }

    return {
        "OTIO_SCHEMA": "Timeline.1", "name": rd.name,
        "tracks": [
            {"OTIO_SCHEMA": "Track.1", "name": "Video", "kind": "Video", "children": [clip("talkcraft", "talkcraft_output.mp4")]},
            {"OTIO_SCHEMA": "Track.1", "name": "Audio", "kind": "Audio", "children": [clip("bgm", "bgm.mp3")]},
        ],
    }


def cmd_montage(a):
    cfg = load_cfg()
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    if st["gates"].get("d3") != "approved":
        die("GATE_LOCKED", "D3 BGM 未确认：sop.py bgm → 用户确认 → sop.py approve <run> d3")
    for f in ("talkcraft_output.mp4", "bgm.mp3"):
        if not (rd / f).exists():
            die("PREREQ_MISSING", f"缺 {f}")
    ff = cfg.get("ffmpeg") or ""
    if not ff or not (Path(ff).exists() or shutil.which(ff)):
        die("FFMPEG_MISSING", "config.json 的 ffmpeg 未配置或不存在；运行 sop.py setup")
    info = _probe_media(rd / "talkcraft_output.mp4", cfg)
    dur = info[0] if info else float((probe_duration(rd / "talkcraft_output.mp4", cfg) or "0s").rstrip("s") or 0)
    fps = info[1] if info else 30.0
    if dur <= 0:
        die("BAD_VIDEO", "无法读取 talkcraft_output.mp4 时长")
    out = rd / "final_montage.mp4"
    fade_out = max(0.0, dur - 1.8)
    fc = (f"[0:a]asplit=2[v][sc];[1:a]volume=1.4,afade=t=in:st=0:d=1.5,"
          f"afade=t=out:st={fade_out:.2f}:d=1.8[bg];"
          f"[bg][sc]sidechaincompress=threshold=0.22:ratio=3.5:attack=15:release=350[duck];"
          f"[v][duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.92:level=false[a]")
    premix = rd / "logs" / "montage_premix.wav"
    # BGM 短于成片时 -stream_loop -1 循环铺满（否则 amix duration=first 会在 BGM 结束时截断人声）
    args = [ff, "-y", "-v", "error", "-i", str(rd / "talkcraft_output.mp4"), "-stream_loop", "-1", "-i", str(rd / "bgm.mp3"),
            "-filter_complex", fc, "-map", "[a]", "-c:a", "pcm_s16le", "-ar", "48000", "-t", f"{dur:.3f}", str(premix)]
    rc, tl = run_logged(args, rd, rd / "logs" / "montage.log", timeout=1800)
    if rc != 0 or not premix.exists() or premix.stat().st_size < 1000:
        die("MONTAGE_FAILED", f"rc={rc}; 见 runs/{rid}/logs/montage.log", tl)
    # 两遍 loudnorm 母带 -14 LUFS（先量测再线性归一，避免单遍动态模式压瞬态；规范借自 doorlessai/explainer-video）
    ln_base = "loudnorm=I=-14:TP=-1.5:LRA=11"
    rc, tl = run_logged([ff, "-hide_banner", "-nostats", "-i", str(premix), "-af", ln_base + ":print_format=json",
                         "-f", "null", "-"], rd, rd / "logs" / "loudnorm.log", timeout=600)
    measured = _parse_loudnorm((rd / "logs" / "loudnorm.log").read_text(encoding="utf-8", errors="replace"))
    if measured:
        af = (f"{ln_base}:measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
              f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
              f"offset={measured['target_offset']}:linear=true,aresample=48000")
    else:
        af = ln_base + ",aresample=48000"
    args = [ff, "-y", "-v", "error", "-i", str(rd / "talkcraft_output.mp4"), "-i", str(premix),
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k",
            "-t", f"{dur:.3f}", str(out)]
    rc, tl = run_logged(args, rd, rd / "logs" / "montage.log", timeout=1800)
    premix.unlink(missing_ok=True)
    if rc != 0 or not out.exists() or out.stat().st_size < 10000:
        die("MONTAGE_FAILED", f"rc={rc}; 见 runs/{rid}/logs/montage.log", tl)
    frames = int(round(dur * fps))
    wj(rd / "timeline.otio", build_otio(rd, frames, fps))
    st.setdefault("artifacts", {}).update({"montage": "final_montage.mp4", "timeline": "timeline.otio"})
    save_state(st)
    say([f"final_montage.mp4 {probe_duration(out, cfg)} + timeline.otio OK", f"next: sop.py deliver {rid}"])


def cmd_deliver(a):
    st = load_state(a.run)
    rid = st["runId"]
    rd = run_dir(rid)
    gates = st["gates"]
    miss = [f for f in REQUIRED_DELIVERY if not (rd / f).exists()]
    if st.get("kind") == "model-review" and not (rd / "benchmark.json").exists():
        miss.append("benchmark.json")
    if gates.get("s1") != "approved":
        miss.append("S1台词确认")
    if gates.get("a1") != "approved":
        miss.append("A1素材确认")
    if gates.get("d1") not in ("approved", "skipped"):
        miss.append("D1确认")
    if gates.get("d2") != "approved":
        miss.append("D2首镜确认")
    if gates.get("d3") != "approved":
        miss.append("D3 BGM确认")
    if miss:
        die("NOT_READY", "未完成: " + ", ".join(miss))
    dst = DELIVERY / rid
    if dst.exists():
        shutil.rmtree(dst)
    st["delivered"] = True
    st["deliveredAt"] = now()
    st["deliveryPath"] = str(dst)
    save_state(st)

    def ignore(dirpath, names):
        skip = {"logs", "__pycache__", "node_modules", ".git", ".venv", "out", "dist"}
        return [n for n in names if n in skip or n.endswith(".tmp")]

    shutil.copytree(rd, dst, ignore=ignore, symlinks=True)
    files = [{"path": p.relative_to(dst).as_posix(), "bytes": p.stat().st_size} for p in dst.rglob("*") if p.is_file()]
    wj(dst / "manifest.json", {"runId": rid, "deliveredAt": st["deliveredAt"], "kind": st.get("kind"),
                               "title": st.get("title"), "model": st.get("model"), "files": files})
    total = sum(f["bytes"] for f in files)
    top = [f["path"] for f in files if "/" not in f["path"]]
    say([f"DELIVERED {dst} | {len(files)} files | {total / 1048576:.1f} MB",
         "交付完成，停止。禁止调用任何发布/投稿 API。"] + top[:12])


def cmd_status(a):
    if a.run:
        st = load_state(a.run)
        rid = st["runId"]
        rd = run_dir(rid)
        g = st["gates"]
        have = [f for f in REQUIRED_DELIVERY if (rd / f).exists()]
        label = st.get("title") or st.get("model") or "?"
        say([f"RUN {rid} | {label}",
             f"gates s1={g.get('s1')} a1={g.get('a1')} d1={g.get('d1')} d2={g.get('d2')} d3={g.get('d3')} delivered={bool(st.get('delivered'))}",
             "have: " + (", ".join(have) or "-"),
             f"next: {next_step(st)}"])
        return
    runs = sorted(RUNS.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[:5] if RUNS.exists() else []
    out = ["RUNS (latest)"]
    for p in runs:
        st = rj(p / "state.json")
        if st:
            out.append(f"- {p.name} | {st.get('title') or st.get('model', '?')} | next: {next_step(st)}")
    if len(out) == 1:
        out.append("(none) 先 sop.py init \"<主题>\" 或 sop.py intel")
    say(out)


def main():
    ap = argparse.ArgumentParser(prog="sop.py")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(func=cmd_doctor)
    p = sub.add_parser("setup"); p.add_argument("--python", default=""); p.add_argument("--ffmpeg", default="")
    p.add_argument("--ref", default=""); p.add_argument("--tts-python", default="")
    p.add_argument("--yt-dlp", default="")
    p.add_argument("--talkcraft-skill", default="")
    p.add_argument("--non-interactive", action="store_true"); p.set_defaults(func=cmd_setup)

    p = sub.add_parser("init"); p.add_argument("title"); p.add_argument("--slug", default=""); p.add_argument("--source", default=""); p.set_defaults(func=cmd_init)
    p = sub.add_parser("intel"); p.add_argument("--hours", type=int, default=24); p.add_argument("--limit", type=int, default=10); p.set_defaults(func=cmd_intel)
    p = sub.add_parser("new"); p.add_argument("index", type=int); p.set_defaults(func=cmd_new)
    p = sub.add_parser("radar"); p.add_argument("grep", nargs="?", default=""); p.add_argument("--limit", type=int, default=25); p.set_defaults(func=cmd_radar)
    p = sub.add_parser("benchmark"); p.add_argument("run"); p.add_argument("--match", default=""); p.set_defaults(func=cmd_benchmark)
    p = sub.add_parser("brief"); p.add_argument("run"); p.set_defaults(func=cmd_brief)
    p = sub.add_parser("assets"); p.add_argument("run"); p.set_defaults(func=cmd_assets)
    p = sub.add_parser("fetch"); p.add_argument("run"); p.add_argument("url"); p.add_argument("--name", default="")
    p.add_argument("--audio-only", action="store_true"); p.add_argument("--max-height", type=int, default=0); p.set_defaults(func=cmd_fetch)
    p = sub.add_parser("voice"); p.add_argument("run"); p.set_defaults(func=cmd_voice)
    p = sub.add_parser("lensflow"); p.add_argument("run"); p.set_defaults(func=cmd_lensflow)
    p = sub.add_parser("approve"); p.add_argument("run"); p.add_argument("gate"); p.add_argument("--select", default=""); p.add_argument("--preview", default=""); p.add_argument("--note", default=""); p.set_defaults(func=cmd_approve)
    p = sub.add_parser("bgm"); p.add_argument("run"); p.add_argument("path"); p.set_defaults(func=cmd_bgm)
    p = sub.add_parser("done"); p.add_argument("run"); p.add_argument("stage"); p.add_argument("--file", default=""); p.set_defaults(func=cmd_done)
    p = sub.add_parser("montage"); p.add_argument("run"); p.set_defaults(func=cmd_montage)
    p = sub.add_parser("deliver"); p.add_argument("run"); p.set_defaults(func=cmd_deliver)
    p = sub.add_parser("status"); p.add_argument("run", nargs="?", default=""); p.set_defaults(func=cmd_status)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
