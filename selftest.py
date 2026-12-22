#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sop.py 离线自检：S1/A1/D1/D2/D3 门禁顺序 / 确认留痕 / 交付打包（临时目录，不碰真实 state）"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOP = str(ROOT / "sop.py")


def run(state, *args):
    env = dict(os.environ, MR_STATE_DIR=str(state), MR_DELIVERY_DIR=str(state / "delivery"))
    r = subprocess.run([sys.executable, SOP, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    tmp = Path(tempfile.mkdtemp(prefix="mr-selftest-"))
    try:
        data = tmp / "data"
        data.mkdir(parents=True)
        (data / "candidates.json").write_text(json.dumps({
            "generatedAt": "2026-12-15T00:00:00Z", "hours": 24,
            "candidates": [{"idx": 1, "name": "Test/Model-8B", "source": "hf", "publishedAt": "2026-12-15T00:00:00Z", "url": "https://huggingface.co/Test/Model-8B"}],
        }), encoding="utf-8")

        rc, out = run(tmp, "new", "1")
        assert rc == 0 and "run " in out, out
        rid = out.splitlines()[0].split()[1]
        rd = tmp / "runs" / rid
        assert (rd / "trigger.json").exists()

        rc, out = run(tmp, "new", "9")
        assert rc != 0, out

        # 通用主题 run：不需要 benchmark，先写稿 → S1 确认 → 素材 → A1 确认
        rc, out = run(tmp, "init", "任意主题视频", "--slug", "any-topic")
        assert rc == 0 and "run any-topic-" in out, out
        gid = out.splitlines()[0].split()[1]
        grd = tmp / "runs" / gid
        gst = json.loads((grd / "state.json").read_text(encoding="utf-8"))
        assert gst.get("kind") == "generic" and gst.get("title") == "任意主题视频", gst
        assert gst["gates"].get("s1") == "pending" and gst["gates"].get("a1") == "pending", gst
        rc, out = run(tmp, "status", gid)
        assert rc == 0 and "script.txt" in out and "benchmark" not in out, out
        rc, out = run(tmp, "voice", gid)
        assert rc != 0 and "NO_SCRIPT" in out, out

        # S1：未确认台词不能配音；修改台词后确认失效
        script = grd / "script.txt"
        script.write_text("这是一段测试口播稿，用来说明台词必须先给用户确认。" * 2, encoding="utf-8")
        rc, out = run(tmp, "voice", gid)
        assert rc != 0 and "GATE_LOCKED" in out, out
        rc, out = run(tmp, "approve", gid, "s1")
        assert rc != 0 and "NEED_CONFIRMATION" in out, out
        rc, out = run(tmp, "approve", gid, "s1", "--note", "用户确认台词")
        assert rc == 0, out
        assert (grd / "script_review.json").exists()
        script.write_text("这是一段测试口播稿，用户确认后又被改动了。" * 2, encoding="utf-8")
        rc, out = run(tmp, "voice", gid)
        assert rc != 0 and "SCRIPT_CHANGED" in out, out
        rc, out = run(tmp, "approve", gid, "s1", "--note", "用户再次确认台词")
        assert rc == 0, out

        # A1：素材清单 + 用户确认；素材变化后 A1 自动失效
        rc, out = run(tmp, "approve", gid, "a1", "--note", "用户确认素材")
        assert rc != 0 and "NEED_ASSETS" in out, out
        (grd / "assets" / "inbox").mkdir(parents=True)
        (grd / "assets" / "inbox" / "pic.png").write_bytes(b"png" * 100)
        (grd / "assets" / "sources.json").write_text(json.dumps({
            "assets/inbox/pic.png": {"source": "test", "url": "https://example.com/pic"},
        }), encoding="utf-8")
        rc, out = run(tmp, "assets", gid)
        assert rc == 0 and "assets 1" in out and "pic.png" in out, out
        rc, out = run(tmp, "approve", gid, "a1")
        assert rc != 0 and "NEED_CONFIRMATION" in out, out
        rc, out = run(tmp, "approve", gid, "a1", "--note", "用户确认素材")
        assert rc == 0, out
        assert (grd / "asset_review.json").exists()
        (grd / "assets" / "inbox" / "pic2.jpg").write_bytes(b"jpg" * 100)
        rc, out = run(tmp, "assets", gid)
        assert rc == 0 and "assets 2" in out and "重新确认" in out, out
        gst = json.loads((grd / "state.json").read_text(encoding="utf-8"))
        assert gst["gates"]["a1"] == "pending", gst
        rc, out = run(tmp, "approve", gid, "a1", "--note", "用户确认素材v2")
        assert rc == 0, out

        # D1：无素材库自动跳过
        rc, out = run(tmp, "lensflow", gid)
        assert rc == 0 and "skipped" in out, out
        assert (grd / "selected_shots.json").exists()
        rc, out = run(tmp, "approve", gid, "d1", "--note", "late")
        assert rc != 0 and "GATE_NOT_PENDING" in out, out

        # 模拟配音/字幕产物
        (grd / "voiceover.wav").write_bytes(b"0" * 2000)
        (grd / "subtitles.srt").write_text("x" * 50, encoding="utf-8")
        (grd / "preview.png").write_bytes(b"png" * 100)
        rc, out = run(tmp, "approve", gid, "d2")
        assert rc != 0 and "NEED_PREVIEW" in out, out
        rc, out = run(tmp, "approve", gid, "d2", "--preview", "preview.png")
        assert rc == 0, out
        assert (grd / "first_shot.json").exists()
        (grd / "talkcraft_output.mp4").write_bytes(b"0" * 20000)
        rc, out = run(tmp, "done", gid, "d2", "--file", "talkcraft_output.mp4")
        assert rc == 0, out
        gbgm = tmp / "gbgm.mp3"
        gbgm.write_bytes(b"mp3" * 500)
        rc, out = run(tmp, "bgm", gid, str(gbgm))
        assert rc == 0, out
        rc, out = run(tmp, "montage", gid)
        assert rc != 0 and "GATE_LOCKED" in out, out
        rc, out = run(tmp, "approve", gid, "d3")
        assert rc == 0, out
        (grd / "final_montage.mp4").write_bytes(b"0" * 20000)
        (grd / "timeline.otio").write_text("{}", encoding="utf-8")
        rc, out = run(tmp, "deliver", gid)
        assert rc == 0 and "DELIVERED" in out, out
        assert not (grd / "benchmark.json").exists()

        # 模型测评预设：benchmark 前置；未确认 D2 不能 done
        for name, size in [("benchmark.json", 50), ("script.txt", 80), ("voiceover.wav", 2000), ("subtitles.srt", 50)]:
            (rd / name).write_text("x" * size, encoding="utf-8")
        (rd / "preview.png").write_bytes(b"png" * 100)
        rc, out = run(tmp, "done", rid, "d2", "--file", "tc.mp4")
        assert rc != 0 and "GATE_LOCKED" in out, out
        rc, out = run(tmp, "approve", rid, "d2", "--preview", "preview.png")
        assert rc != 0 and "GATE_LOCKED" in out, out  # S1/A1 未确认
        rc, out = run(tmp, "approve", rid, "s1", "--note", "用户确认台词")
        assert rc == 0, out
        rc, out = run(tmp, "assets", rid)
        assert rc == 0 and "assets 0" in out, out
        rc, out = run(tmp, "approve", rid, "a1", "--note", "纯代码动效，无需外部素材")
        assert rc == 0, out
        rc, out = run(tmp, "lensflow", rid)
        assert rc == 0 and "skipped" in out, out
        rc, out = run(tmp, "approve", rid, "d2", "--preview", "preview.png")
        assert rc == 0, out
        rc, out = run(tmp, "done", rid, "d2", "--file", "tc.mp4")
        assert rc != 0 and "FILE_MISSING" in out, out

        # D3：先有 BGM 文件才能 approve，montage 在确认前被锁
        rc, out = run(tmp, "approve", rid, "d3")
        assert rc != 0 and "NEED_BGM" in out, out
        bgm = tmp / "my.mp3"
        bgm.write_bytes(b"mp3" * 500)
        rc, out = run(tmp, "bgm", rid, str(bgm))
        assert rc == 0, out
        rc, out = run(tmp, "montage", rid)
        assert rc != 0 and "GATE_LOCKED" in out, out
        rc, out = run(tmp, "approve", rid, "d3")
        assert rc == 0, out

        # montage 在缺少 ffmpeg 配置时给出明确错误（不静默失败）
        (rd / "talkcraft_output.mp4").write_bytes(b"0" * 20000)
        rc, out = run(tmp, "montage", rid)
        assert rc != 0 and ("FFMPEG_MISSING" in out or "BAD_VIDEO" in out), out

        # OTIO 生成器自检
        code = ("import os,sys; os.environ['MR_STATE_DIR']=sys.argv[1]; sys.path.insert(0,sys.argv[2]); "
                "import sop; from pathlib import Path; "
                "tl=sop.build_otio(Path(sys.argv[1]),30,30.0); "
                "assert tl['tracks'][0]['children'][0]['source_range']['duration']['value']==30; "
                "assert tl['tracks'][1]['kind']=='Audio'; print('OTIO_OK')")
        r = subprocess.run([sys.executable, "-c", code, str(tmp), str(ROOT)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        assert r.returncode == 0 and "OTIO_OK" in r.stdout, r.stdout + r.stderr

        # loudnorm 量测 JSON 解析（两遍母带 -14 LUFS）
        code = ("import os,sys,json; os.environ['MR_STATE_DIR']=sys.argv[1]; sys.path.insert(0,sys.argv[2]); "
                "import sop; "
                "d={'input_i':'-18.2','input_tp':'-2.1','input_lra':'6.5','input_thresh':'-28.5','target_offset':'0.2'}; "
                "m=sop._parse_loudnorm('x\\n'+json.dumps(d)+'\\ny'); "
                "assert m and m['input_i']=='-18.2' and m['target_offset']=='0.2'; "
                "assert sop._parse_loudnorm('no json') is None; print('LN_OK')")
        r = subprocess.run([sys.executable, "-c", code, str(tmp), str(ROOT)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        assert r.returncode == 0 and "LN_OK" in r.stdout, r.stdout + r.stderr

        # 台词同步文本工具自检（script + timing + cues → 段落/逐句时间轴）
        tproto = grd / "talkcraft" / "remotion" / "src"
        tproto.mkdir(parents=True, exist_ok=True)
        (tproto / "timing.json").write_text(json.dumps({
            "totalSec": 2.0,
            "paragraphs": [{"start": 0.0, "end": 2.0, "charStart": 0, "charEnd": 2}],
            "chars": [{"ch": "测"}, {"ch": "试"}],
        }), encoding="utf-8")
        (tproto / "cues.json").write_text(json.dumps([{"start": 0.05, "end": 2.0, "text": "测试"}]), encoding="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "timed_script.py"), str(grd)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        assert r.returncode == 0 and (grd / "台词同步文本.txt").exists(), r.stdout + r.stderr
        ts_txt = (grd / "台词同步文本.txt").read_text(encoding="utf-8-sig")
        assert "一、段落时间轴" in ts_txt and "[00:00.1 → 00:02.0]  测试" in ts_txt, ts_txt

        # talkcraft 输出 + montage 产物
        rc, out = run(tmp, "deliver", rid)
        assert rc != 0 and "NOT_READY" in out, out
        (rd / "final_montage.mp4").write_bytes(b"0" * 20000)
        (rd / "timeline.otio").write_text("{}", encoding="utf-8")

        rc, out = run(tmp, "deliver", rid)
        assert rc == 0 and "DELIVERED" in out, out
        dst = tmp / "delivery" / rid
        assert (dst / "manifest.json").exists() and (dst / "final_montage.mp4").exists()
        assert not (dst / "logs").exists()
        assert "禁止调用任何发布" in out

        rc, out = run(tmp, "status", rid)
        assert rc == 0 and "done (delivered)" in out, out
        print("SELFTEST OK")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
