#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sop.py 离线自检：门禁顺序 / 确认留痕 / 交付打包（临时目录，不碰真实 state）"""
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

        # 通用主题 run：不需要 benchmark，直接写稿进入 voice
        rc, out = run(tmp, "init", "任意主题视频", "--slug", "any-topic")
        assert rc == 0 and "run any-topic-" in out, out
        gid = out.splitlines()[0].split()[1]
        grd = tmp / "runs" / gid
        gst = json.loads((grd / "state.json").read_text(encoding="utf-8"))
        assert gst.get("kind") == "generic" and gst.get("title") == "任意主题视频", gst
        rc, out = run(tmp, "status", gid)
        assert rc == 0 and "script.txt" in out and "benchmark" not in out, out
        rc, out = run(tmp, "voice", gid)
        assert rc != 0 and "NO_SCRIPT" in out, out

        # 通用 run 不需要 benchmark 也能走完门禁与交付
        for name, size in [("script.txt", 50), ("voiceover.wav", 2000), ("subtitles.srt", 50), ("selected_shots.json", 50)]:
            (grd / name).write_text("x" * size, encoding="utf-8")
        rc, out = run(tmp, "lensflow", gid)
        assert rc == 0 and "skipped" in out, out
        (grd / "preview.png").write_bytes(b"png" * 100)
        rc, out = run(tmp, "approve", gid, "d2", "--preview", "preview.png")
        assert rc == 0, out
        (grd / "talkcraft_output.mp4").write_bytes(b"0" * 20000)
        rc, out = run(tmp, "done", gid, "d2", "--file", "talkcraft_output.mp4")
        assert rc == 0, out
        gbgm = tmp / "gbgm.mp3"
        gbgm.write_bytes(b"mp3" * 500)
        rc, out = run(tmp, "bgm", gid, str(gbgm))
        assert rc == 0, out
        rc, out = run(tmp, "approve", gid, "d3")
        assert rc == 0, out
        (grd / "final_montage.mp4").write_bytes(b"0" * 20000)
        (grd / "timeline.otio").write_text("{}", encoding="utf-8")
        rc, out = run(tmp, "deliver", gid)
        assert rc == 0 and "DELIVERED" in out, out
        assert not (grd / "benchmark.json").exists()

        # 预置产物（模拟前序阶段已完成）
        for name, size in [("benchmark.json", 50), ("script.txt", 50), ("voiceover.wav", 2000), ("subtitles.srt", 50), ("selected_shots.json", 50)]:
            (rd / name).write_text("x" * size, encoding="utf-8")

        # D2 未确认时不能 done
        rc, out = run(tmp, "approve", rid, "d2", "--preview", "preview.png")
        assert rc != 0 and "PREVIEW_MISSING" in out, out
        rc, out = run(tmp, "done", rid, "d2", "--file", "tc.mp4")
        assert rc != 0 and "GATE_LOCKED" in out, out
        (rd / "preview.png").write_bytes(b"png" * 100)

        # D1：无素材库自动跳过
        rc, out = run(tmp, "lensflow", rid)
        assert rc == 0 and "skipped" in out, out
        rc, out = run(tmp, "approve", rid, "d1", "--note", "late")
        assert rc != 0 and "GATE_NOT_PENDING" in out, out

        rc, out = run(tmp, "approve", rid, "d2")
        assert rc != 0 and "NEED_PREVIEW" in out, out
        rc, out = run(tmp, "approve", rid, "d2", "--preview", "preview.png")
        assert rc == 0, out
        assert (rd / "first_shot.json").exists()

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

        # talkcraft 输出 + montage 产物
        (rd / "talkcraft_output.mp4").write_bytes(b"0" * 20000)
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
