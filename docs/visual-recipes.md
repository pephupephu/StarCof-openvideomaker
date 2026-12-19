# 视觉灵感卡 · awesome-opus5-5-videos 精选

> 来源：[yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos)（MIT，703 条 Claude Opus 5.5 代码动画提示词：motion 369 / 3d 117 / explainer 116 / interactive 101，另有 418 条在线 remake）。
> 快照日期：2026-12-19。**只借手法与结构，不整包搬 prompt、不搬视频素材**；原视频与 prompt 归各创作者所有，引用时保留作者与原帖链接。
> 配套：[video-talkcraft](https://github.com/Vincentwei1021/video-talkcraft) + [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) 管镜头语法与 Remotion 实现；本文档管「这一段给什么新点子」；选型/组件见 `docs/video-tech-research.md`。

## 什么时候用

- **D2 首镜 / 全片分镜卡住时**：按关键词挑 1–3 条，只看它的「形式概念、视觉规则、节奏约束」，再改写成 Remotion 镜头卡与组件，**不要直接抄 HTML 代码**（对方多是单文件 Canvas/SVG/GSAP 演示，没有口播、字幕、PIP 与门禁）。
- 优先看 **explainer / motion** 两类；`interactive`（游戏、可交互）不适合线性口播片。
- 全片 60 秒以上时，不要每段一个风格：先定 1 个贯穿母题 + 1 套色板/字体/安全边，再在每段换「一个形式变化」。

## 精选 14 条

| # | 条目（作者 · 技术） | 原 prompt 一句话 | 可借用的手法 | 怎么落到本 SOP |
|---|---|---|---|---|
| 1 | [kloss-xyz-067876](https://x.com/kloss_xyz/status/2103652674336067876) · kloss_xyz · Canvas/SVG/CSS | “make a video highlighting key moments in the history of AI.” | 编年史不要做成 PPT：让关键节点自己成为画面主角，一句话一个视觉事件 | 历史/年度回顾类选题的默认结构 |
| 2 | [retropunkai-277590](https://x.com/RetropunkAI/status/2103237989065277590) · RetropunkAI · Canvas/SVG/GSAP | 30–60s 讲清 Sphere 场馆从动工到今天，带维基链接与图片文件夹 | 先给极简骨架，再逐层加细节长成成品；资料链接 + 本地图片一起喂 | 用官方截图当「事件卡」时：先线稿/轮廓，再填入真实截图 |
| 3 | [emollick-019567](https://x.com/emollick/status/2103688362960019567) · emollick · Canvas | 解释递归，但每段解释都换一种完全不同的视频风格，自指、聪明、快节奏 | 同一概念多风格切换，天然防审美疲劳；自指梗可做回扣 | 长视频每 15–20s 换一次「版式/配色/节奏」，母题不变 |
| 4 | [astrothewizard-618782](https://x.com/AstroTheWizard/status/2103629247751618782) · AstroTheWizard · Canvas | 60s 自主完成的光子旅程 explainer：故事书风格、给光子人格、真实模拟随机漫步、真实数字、幽默 gags、烧录字幕、配乐卡点 | 说明文也可以有主角和性格；能模拟就真模拟；用拟声词/小角色/callback 抓注意力；静音可读 | 给抽象概念配一个「实习生/小机器人」式角色；每个数字都要真实 |
| 5 | [ror-fly-880547](https://x.com/Ror_Fly/status/2102853258582880547) · Ror_Fly · Canvas | 30s 鸡尾酒配方动效：从空杯到成品，步骤和用量随加入呈现 | 流程/配方类 = 状态机：每个材料/步骤入画时同步标签与计数 | 步骤、流水线、Agent 工作流用同一「状态机 + 逐项入画」模板 |
| 6 | [gdgtify-130294](https://x.com/Gdgtify/status/2105570411870130294) · Gdgtify · HTML/SVG/Canvas | 20s 动态字体演讲 “BUILD THE FLOOR”：每句话重排整个画面场域，每个词有「场角色」，无音频也能读懂 | 让文字本身响应语义（排斥/下沉/反转/摊平），而不是给文字配插图；先写死 art direction 与禁项 | 金句/结论卡：让大字与图形发生物理关系，避免「标题 + 装饰」 |
| 7 | [howdevelop-733090](https://x.com/HowDevelop/status/2103840883812733090) · HowDevelop · Remotion/Canvas 可选 | 15s 开发者工具发布片：1920×1080@30、真实可编辑文字与矢量、原创电子音效卡点、静音也成立、保留 9:16 安全区 | 发布片规格写法：帧率/时长/安全区/音效/交付物一次写清；不用 AI 图里的假文字 | 写渲染子代理 brief 时直接照这个清单列硬规格 |
| 8 | [daniel-haida-636937](https://x.com/daniel_haida/status/2104139720829636937) · daniel_haida · React + Remotion | 记账 App 15s 产品片：「every frame is code」，配乐用 Python 正弦/噪声合成，1 prompt + 2 轮反馈 | 先读真实 repo / 品牌 tokens / 最新截图再设计；先定「要观众产生什么反应」，再定风格组合；明确写 NOT 什么 | 最贴近本仓库的参考：Remotion 工程 + 真实素材 + 两轮反馈收尾 |
| 9 | [anabology-491441](https://x.com/anabology/status/2103534482930491441) · anabology · Canvas + AI image | 约 9600 字符长 prompt：重做一支音乐视频，纸感 JS 动画、歌词嵌入画面、连贯风格、多轮截图复盘 | 文字有时大字有时字幕；角色在右、大字在左；开场先给强视觉钩子；强调「先想清楚构图与时间，再动手」 | 与 PIP 版式天然契合：左大字/字幕，右下角色；先定钩子再定分镜 |
| 10 | [koushikde-937635](https://x.com/_koushikde_/status/2105730717455937635) · _koushikde_ · HTML seek(t) + Playwright | 15s 简历动效：一个橙色 accent 贯穿转场；springs never linear；每次状态变化卡在拍上；不要角标、不要假 HUD 数字 | 约束清单比形容词有用：accent 唯一、缓动统一、卡点、禁项 | 写进 D2 brief 的「硬约束」段；字幕/转场/数字出现都对齐逐字时间轴 |
| 11 | [heyiamnick-119558](https://x.com/heyiamnick/status/2109174851412119558) · heyiamnick · Canvas | 30s 循环 showreel：一条铅笔线被「升职」三次（纸上石墨→蓝图导线→黑底全息），每个镜头由上一个变形而来，无 cut 无 fade，机位锁定 | 单一母题贯穿 + 连续变形转场；机位不动、物体动；每阶段 accent 是下一阶段底色 | 年度片可试：同一条「进度条/工牌」从 2023 变形到 2026 |
| 12 | [moritzkremb-466494](https://x.com/moritzkremb/status/2103066071838466494) · moritzkremb · SVG/GSAP | 找一家真实 SaaS，抓真实素材与图片，做产品发布片 | 真实产品截图/界面比纯抽象更可信 | 已确认的官方页面截图按「事件卡」切入，不整屏堆砌 |
| 13 | [lukasersil-726495](https://x.com/lukasersil/status/2103742861971726495) · lukasersil · Three.js/GLSL/Canvas | 15s showreel：kinetic typography、2D/3D 动画、抽象几何、平滑转场 | 3D 只用在「一个形式概念」上（球体/网格/粒子），不做无意义旋转 | 世界模型、实时翻译、开源权重可视化可借 3D 球体/粒子 |
| 14 | [alexalbert-274839](https://x.com/alexalbert__/status/2102466523164274839) · alexalbert__ · Blender/Three.js | 重建 1906 年旧金山 Market Street 街景 | 时代感来自真实细节与重建，不是滤镜；成本高，慎用 | 只有主题需要「年代重建」时才考虑，常规口播片跳过 |

## 可复用的提示词写法（7 条）

1. **一句话先定形式概念**：每个场景只有一个强形式概念（one strong formal idea per scene）+ 一个贯穿母题（一条线 / 一个 accent 色 / 一个角色）。
2. **先写死视觉规则**：字体、色板、安全边、镜头（锁定或极缓推拉）、禁项（no corner labels / no fake HUD numbers / no linear easing）。
3. **先定观众反应**：例如「Wait, this is a …?」「看完记住一句话」，再反推风格组合。
4. **节奏写进 brief**：每 2–4 秒一次状态变化；缓动用 spring；转场/数字/大字对齐逐字时间轴；静音也能看懂。
5. **文案即画面**：关键大字嵌入构图（左大字/字幕，右下 PIP），字幕与大字段位分工，避免两套大字互相打架。
6. **多轮截图复盘**：渲染后抽帧逐拍检查遮挡、重叠、可读性；像 daniel_haida 那样「1 prompt + 2 轮反馈」就收工。
7. **授权干净**：只借手法与结构；引用原 prompt 保留作者与原帖链接；不把版权不明的视频/音乐/图片剪进成片。

## 不适合直接搬的部分

- **单文件 HTML / Playwright 录屏流程**：本仓库用 Remotion + 逐字时间轴 + 门禁，直接搬会丢字幕同步、PIP、审核记录。
- **interactive / games 分类**：101 条，多为可交互玩具或游戏，不适合线性口播片。
- **多数一句话 prompt**：真正可复用的是它的「视觉规则 + 节奏 + 禁项」，不是那一句话本身；长 prompt（如 #8 #9 #10 #11）更值得看写法。
- **Skillry 链接**：第三方展示站带推广参数，仅作观看原片/remake 用，不进成片与交付包。
