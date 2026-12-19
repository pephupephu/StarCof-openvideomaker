---
name: openvideomaker
description: 任意主题的克隆口播视频流水线（StarCof OpenVideoMaker v2.1）：主题/文案→口播稿→克隆配音+字幕→D1/D2/D3 人工门禁→Remotion 渲染→BGM 混音→可编辑视频包交付。也包含可选的模型测评预设（真实 benchmark 数据）。用户说"做口播视频 / 把文案做成视频 / 任意内容视频 / 科普视频 / 模型测评快反 / 按 SOP 做视频"时使用。
---

# StarCof OpenVideoMaker v2.1（省 token Agent 入口）

先确认仓库根目录（下称 `<REPO>`）。所有状态、日志、产物在 `<REPO>\state\`；只通过 `sop.py` 操作，**不要读日志 / 不要 cat JSON / 不要复述 SOP 原文**。
完整环境、命令、门禁、踩坑、交付清单见 `<REPO>\docs\AGENT_GUIDE.zh-CN.md`（需要细节时再读）。
命令里的 `sop.py` 指 `python <REPO>\sop.py`（用 `sop.py setup` 选定的 Python；下文简写）。

## 流程（每步只回用户 ≤5 行）
1. `sop.py doctor` 体检；缺项如实告诉用户，并给 `sop.py setup` 或下载链接（Python / ffmpeg / VoiceStudio / Node.js / video-talkcraft）。
2. 创建任务（二选一）：
   - **任意主题**：`sop.py init "<主题或标题>" --slug <英文短名>`。
   - **模型测评预设**：`sop.py intel` → 候选原样给用户选 → `sop.py new <编号>` → `sop.py benchmark <run>`（free-model-radar 真实数据，找不到就停，**绝不伪造**）→ `sop.py brief <run>`。
3. 用 write 工具写 `<REPO>\state\runs\<run>\script.txt`：默认 40–80 秒中文、数字可写汉字、按用户要求调整语言/时长；模型测评只用 brief 真实数据，不编造；通用主题不编造事实。
4. `sop.py voice <run>`（克隆音 + faster-whisper 字幕）。缺参考音频/TTS 配置就停，**禁止默认音色**。字幕 ASR 错字以 `script.txt` 校正。
5. `sop.py lensflow <run>`：无素材库自动跳过；有候选就把候选清单给用户选 → 用户确认后 `sop.py approve <run> d1 --select 1,2`。
6. D2/D3 与重活（video-talkcraft 首镜与全片、渲染、混音）**交给 renderer 子代理**，只收 ≤3 行结论：
   - D2 首镜：子代理按 `video-talkcraft` + `video-shotcraft` 做首镜预览（放进 `runs/<run>/talkcraft/`）→ 预览路径给用户确认 → `sop.py approve <run> d2 --preview <文件>` → 子代理渲全片到 `runs/<run>/talkcraft_output.mp4` → `sop.py done <run> d2 --file <文件>`。
   - D3 BGM：用户给 bgm 文件 → `sop.py bgm <run> <路径>` → 用户确认 → `sop.py approve <run> d3` → `sop.py montage <run>`（ffmpeg 侧链混 BGM + 生成 `timeline.otio`）。
7. `sop.py deliver <run>` → 把返回的 delivery 路径给用户，停止。**不调用任何发布/投稿 API**。

## token 纪律
- 命令失败只看首行 `ERR ...`；只有用户要求才读日志最后 10 行。
- 任何 JSON/候选/清单都不整份朗读；sop.py 已把输出压到 ≤24 行。
- 子代理提示只给输入/输出目录和一句话目标，不让它回传日志或代码。
