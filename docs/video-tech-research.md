# Remotion 商业视频 / 模型测评口播片 · 开源仓库选型调研

> 调研日期：2026-12-18。数据来源：GitHub API / shields.io / npm registry / 官方文档（star 为当日查询值，会变动）。
> 调研基线：一条 Remotion 4.0.519 口播片工程（已装 gsap 3.15.0、animejs 4.5.0、lottie-web 5.13.0、@remotion/{media,media-utils,paths,shapes,noise,lottie,transitions}；12 款 WebGL/GLSL 幕底；`ShotFade` 透明度叠化；`Subtitles.tsx` 整句硬切）。
> 本次只调研并写文档：未改项目、未 clone、未渲染。

## 0. 结论速览

- **首选 3 个**：**Remocn**（935 个 MIT Remotion 组件/59 种转场/字幕与数据组件，shadcn 直接装源码）、**@remotion/effects + @remotion/luts**（原生 LUT 调色、曲线、光溢/漏光，替代 CSS 假调色）、**GSAP SplitText**（项目已装 GSAP，商用免费，补字幕/标题级文字动效）。
- 先做一步：把 Remotion `4.0.519 → 4.0.550`（`lut()` 需 ≥4.0.526，最新 4.0.550）。
- 判断：对「模型测评口播片」，0→1 最大质感边际收益来自 **文字/字幕动效 + 统一调色 + 转场**（低成本）；3D/后期（R3F + postprocessing）是锦上添花的高成本项。

## 1. Top 10 排序（按 质感提升 / 接入成本 / license 风险 综合）

| # | 仓库 / 包 | ★ | License | 最近活跃 | 补什么 | 质感 | 成本 | License 风险 |
|---|---|---|---|---|---|---|---|---|
| 1 | [Remocn/remocn](https://github.com/Remocn/remocn) | 2,242 | MIT | 2026-12-14 | 935 个 MIT Remotion 组件：文字动效、59 转场、shader 背景、caption 系列、数据/对话/代码 UI、完整模板 | 高 | 低 | 低（Remotion License 照旧） |
| 2 | [remotion-dev/remotion](https://github.com/remotion-dev/remotion) → `@remotion/effects` + `@remotion/luts` | 80,172 | Remotion License（`@remotion/luts` npm 标 MIT） | 2026-12-18 | `lut()`、`colorCorrection()`、`curves()`、`levels()`、`lightLeak()` 等 50+ 效果 | 高 | 低（需升版本） | 中（属 Remotion License，公司授权门槛同现有 Remotion） |
| 3 | [greensock/GSAP](https://github.com/greensock/GSAP) SplitText（3.15.1） | 32,480 | GSAP Standard "No Charge" License（**非 OSI**） | 2026-11-04 | 中英逐字/逐词/逐行遮罩文字动效、SplitText/MorphSVG/DrawSVG 全部免费 | 高 | 极低（已装 3.15.0） | 中低（商用免费，但非开源、条款可改、禁无代码竞品工具） |
| 4 | [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber) + `@remotion/three` + [@react-three/postprocessing](https://github.com/pmndrs/react-postprocessing) | 34,487 / 1,978 | MIT（postprocessing 本体 Zlib） | 2026-12-08 / 2026-10-21 | 3D 片头/幕底、Bloom、DOF、色散、噪点、Glitch、暗角 | 极高 | 中高 | 低 |
| 5 | [Curvable/motion](https://github.com/Curvable/motion) | 26 | MIT | 2026（未上 npm） | 14 个确定性 Remotion 场景：StatsGrid、PromptInput、FloatingStack、GrainientBg、Typewriter 等，极贴合模型测评 | 高 | 中（须 vendor 源码） | 低（很新，锁 commit） |
| 6 | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 27,782 | Apache-2.0 | 2026-12-17 | 124 张镜头卡/分镜与镜头调度（已在参考） | 高 | 低（已在用） | 低 |
| 7 | [gl-transitions/gl-transitions](https://github.com/gl-transitions/gl-transitions) | 2,294 | MIT（个别文件头自带 license） | 2026-12-12 | 100+ GLSL 转场，替换透明度叠化 | 中高 | 中 | 低-中（逐个核对文件头） |
| 8 | [librosa/librosa](https://github.com/librosa/librosa) + CC0/免版权音频 | 10,219 | ISC（音频各自 license） | 2026-12-17 | `beat_track` 节拍检测 → 自动卡点（cues/sfx 对齐） | 中高 | 中（多一步 Python） | 低（避开 CC-BY-NC 与 Freesound API 商用条款） |
| 9 | [ruucm/shadergradient](https://github.com/ruucm/shadergradient)（`@shadergradient/react`） | 3,417 | npm 标 MIT；GitHub API 未识别 SPDX | 2026-09-23 | 流动 3D 渐变背景 | 中（已有 12 款幕底，边际收益小） | 低 | 低-中（接入前核对仓库 LICENSE） |
| 10 | ffmpeg（`lut3d`/`noise`/`vignette`/`curves`）+ [OpenColorIO](https://github.com/AcademySoftwareFoundation/OpenColorIO) | OCIO 2,164 | ffmpeg LGPL/GPL（按构建）；OCIO BSD-3 | OCIO 2026-12-11 | 渲染后统一调色、胶片颗粒、色域管理 | 中高 | 低 | 低（LUT/字体授权另核） |

## 2. 其余候选与观察名单

- **R3F 栈细节**：`three` 0.187.0 MIT、`@react-three/drei` 10,295★ MIT、`@remotion/three` 4.0.550 MIT、[template-three](https://github.com/remotion-dev/template-three) 131★ MIT。动画必须用 `useCurrentFrame()` 驱动，禁止用 `useFrame()` 做动画（保证逐帧可复现）；`<Sequence>` 在 `<ThreeCanvas>` 内需 `layout="none"`。渲染成本高（WebGL 逐帧），只建议用于片头/英雄镜头，不做全程幕底。
- **Curvable/motion**：`@curvable/motion` 在 npm registry **404**（README 的 `npm install @curvable/motion` 当前装不到），package.json `main: src/index.ts`，实际用 `npm i github:Curvable/motion` 或直接把 MIT 源码 vendor 进 `src/`。可选 peer：`ogl`（GrainientBg 等 4 个场景）、`@remotion/google-fonts`。
- **gl-transitions**：MIT 仓库，但 LICENSE 明确「个别 transition 文件头自带 license 时以文件头为准」；Remotion 官方有 OpenGL transitions 示例（见 Remotion resources 页）。对口播片建议克制使用，仅用于章节大转场。
- **声音设计**：librosa ISC 可输出 beat/onset 时间表；**Freesound API 仅非商业免费**，商用需另签，且单条素材分 CC0/CC-BY/CC-BY-NC（杜绝 NC）；建议主用 **Kenney（CC0）** 与 **Pixabay（Pixabay Content License，免署名可商用，禁单独转售素材、禁批量抓取）**。这些站点无「免商用」的 API 闭环，人工挑选入库最稳。
- **后期与胶片感**：Remotion 外可用 ffmpeg 原生滤镜（`lut3d`、`noise` 做颗粒、`vignette`、`curves`）统一收尾；OCIO 2,164★ BSD-3 用于专业色彩管理。`mattdesl/glsl-film-grain` 212★ MIT 为参考 shader（2016 年，旧）；`vfx-grain-lavfi` 1★ MIT 可抄滤镜链，活跃度低。
- **动画引擎备选**：anime.js 76,070★ MIT（项目已装 4.5.0，最新 5.1.0）；Motion 36,890★ MIT（npm 15.0.3）。作为 GSAP 的 MIT 替代，功能足够。
- **Lottie / Rive**：lottie-web 33,135★ MIT（已装 5.13.0）；rive-react 1,201★ MIT runtime（npm `@rive-app/react-canvas` 4.45.0 MIT）。Rive Editor 与 Lottie 素材本身的授权另计。
- **观察不主推**：[itsjwill/vanta](https://github.com/itsjwill/vanta) 193★ MIT（40+ 开源仓库拼成的全量 AI 视频引擎，MIT 可商用但引入极重，只做参考）；[av/remotion-bits](https://github.com/av/remotion-bits) 529★ MIT（npm 0.2.1，图表/转场/文字揭示，可作 Remocn 备选）；remotion-captioneer 21★ MIT、remotion-captions-kit 10★ MIT（字幕样式，新而小）；RenderComp/free-remotion-templates 29★ MIT（50 模板，可参考）；**ali-abassi/remotion-templates 72★ 但仓库无 LICENSE 文件，暂不接**；Remotion 官方 `animated-captions` 涉及额外授权说明，暂不接。
- **字体**：OFL 字体可商用（优先 `@remotion/google-fonts`）；PingFang/微软雅黑属系统字体，商业成片前确认授权边界。

## 3. 最值得的 3 个：具体接入点

### 3.1 Remocn（替换：`ShotFade` 叠化、`Subtitles.tsx` 硬切、`s1kit.tsx` 手写文字动效、部分幕底）

1. **准备**（`shadcn init` 不认 Remotion 项目，按 Remocn setup 手写三处）：
   - `components.json` 写入 `"registries": {"@remocn": "https://remocn.dev/r/{name}.json"}`、`"cssVariables": true`（设 `false` 会让 shadcn 改写源码里的 `split(" ")`）。
   - `tsconfig.json` 的 `compilerOptions.paths` 加 `"@/*": ["./src/*"]`（按现有 src 目录定）。
   - `remotion.config.ts` 加同样的 `@/*` alias（Remotion bundler 不读 tsconfig paths）。
2. **装组件**（源码复制进仓库，保留 MIT 声明）：
   `npx shadcn@latest add @remocn/light-leak @remocn/whip-pan @remocn/focus-pull @remocn/caption-karaoke @remocn/rolling-number @remocn/animated-bar-chart @remocn/glass-code-block @remocn/claude-chat @remocn/github-stars`
   （名称来自官方安装页；组件分组/真实 props/`durationInFrames` 以 remocn.dev/docs 为准）
3. **替换映射**：
   - `Main.tsx` 的 `ShotFade` 透明叠化 → Remocn 转场（`light-leak`、`whip-pan`、`focus-pull`、`iris-wipe`、`zoom-blur` 等，或 `@remotion/transitions` 组合）。
   - `Subtitles.tsx` 的 `SubtitleLine` 整句硬现 → `caption-*` 系列（`caption-karaoke`/`caption-highlight-box`/`caption-word-pop`/`caption-rise`）；句级时间沿用 `cues.json`，逐词高亮需 word 级时间戳。
   - `S1Hook.tsx` / `s1kit.tsx` 手写 per-char 入场 → `blur-out-up`、`per-character-rise`、`mask-reveal-up`、`tracking-in`、`inline-pill-takeover`。
   - 模型测评专属：`rolling-number` / `number-wheel`（跑分数字）、`animated-bar-chart`（模型对比）、`github-stars`（HF/GitHub 数据）、`claude-chat` / `chat-gpt` / `opencode`（对话演示）、`glass-code-block`（配置/代码）、`shader-*`（替换 `backdrop.tsx` 部分幕底）。
4. **License**：仓库与组件 MIT（保留版权声明）；Remotion 自身授权仍适用。官方只读 MCP `https://remocn.dev/mcp`（免 key）可让 agent 先 `search_components` / `get_component` 查真实 props。

### 3.2 @remotion/effects + @remotion/luts（替换：CSS filter/叠层假调色、自绘漏光/glow）

1. **升级与安装**：
   `npm i remotion@4.0.550 @remotion/cli@4.0.550 @remotion/media@4.0.550`
   `npx remotion add @remotion/effects @remotion/luts`
   （当前 4.0.519：`lut()` 需 ≥4.0.526，WebGPU 后端 4.0.540+；项目已为幕底设 `Config.setChromiumOpenGlRenderer('angle')`，WebGL2 路径兼容。）
2. **用法**（`effects` prop 只支持 `<Video>`（`@remotion/media`）、`<Img>`、`<Solid>`、`<HtmlInCanvas>`、`<Gif>`、`<CanvasImage>`、`<AnimatedImage>`、shapes；不能直接挂 `<AbsoluteFill>` / `<OffthreadVideo>`）：
```tsx
import {Video} from '@remotion/media';
import {lut} from '@remotion/effects/lut';
import {colorCorrection} from '@remotion/effects/color-correction';
import {curves} from '@remotion/effects/curves';
import {tealOrange} from '@remotion/luts/teal-orange';

<Video src={staticFile('aroll.mp4')} effects={[
  lut({content: tealOrange}),
  colorCorrection({exposure: 0.05, contrast: 1.08, temperature: 0.06, vibrance: 0.15}),
  curves({points: [[0, 0], [0.25, 0.12], [0.75, 0.88], [1, 1]], amount: 0.6}),
]} />
```
3. **替换映射**：
   - 主口播 A-roll 与所有 `@remotion/media` 的 `<Video>`/`<Img>` 素材直接挂 `lut + colorCorrection + curves`，取代散落的 CSS `filter`；`levels({blackPoint, whitePoint, gamma})` 拉回发灰素材。
   - 片头/转场漏光用 `lightLeak()`（`@remotion/effects/light-leak`，旧包 `@remotion/light-leaks` 已弃用）；停止手绘漏光遮罩。
   - 整段场景统一 grade：用 `<HtmlInCanvas>` 包住场景后挂 `effects`；或渲染后用 ffmpeg `lut3d` 套同一份 `.cube` 收尾（颗粒、暗角在 ffmpeg 侧一次做完）。`backdrop.tsx` 的静态 grain 抗色带可保留。
4. **License**：`@remotion/effects` 文档明确「License: Remotion License」——与现有 Remotion 同一授权门槛（>3 员工的营利组织需 Company License）；`@remotion/luts` npm 标 MIT。

### 3.3 GSAP SplitText（替换：`Subtitles.tsx` 硬切字幕、`s1kit.tsx` 手写逐字进场）

1. **安装**：项目已有 `gsap@3.15.0`，`npm i gsap@3.15.1` 即可；SplitText 自 GSAP 3.13 起随主包免费（`import {SplitText} from 'gsap/SplitText'`，`gsap.registerPlugin(SplitText)`）。
2. **Remotion 内必须「暂停 timeline + 按帧 seek」**（禁止自动播放，否则渲染不可复现）：
```tsx
useLayoutEffect(() => {
  const split = SplitText.create(ref.current!, {type: 'chars,words,lines', mask: 'lines'});
  tl.current = gsap.timeline({paused: true})
    .from(split.chars, {yPercent: 110, opacity: 0, stagger: 0.02, duration: 0.5, ease: 'power3.out'});
  return () => { tl.current?.kill(); split.revert(); };
}, [text]);
useLayoutEffect(() => { tl.current?.seek(frame / fps); }, [frame, fps]);
```
   等字体就绪（`delayRender()` + `document.fonts.ready`）后再 SplitText；中文可用 `type:'chars'` 按字，或手动按词组拆再逐组。每镜只建一次，避免重复拆分。
3. **替换映射**：`Subtitles.tsx` 的整句硬切 → 关键词逐词上浮/mask reveal（只动重点词，别整句逐字飞入）；`s1kit.tsx` 的手写 per-char stagger 与自定义 `EASE` → `power3.out` / `expo.out` + stagger；`S1Hook.tsx` 的 B 幕 outline-word-fill 可用 SplitText 分字。保持现有镜头语言：文字动效只在起手 12–18 帧完成，不抢相机极缓推拉。
4. **License**：GSAP Standard "No Charge" License（gsap.com/community/standard-license）：商业使用免费（含 SplitText/MorphSVG 等原 Club 插件）；**非 OSI 开源**；禁止用于「无代码可视化动画搭建工具」等与 Webflow 竞争的产品；Webflow 可修订/终止条款。官方 FAQ 明确商业项目免费、AI 生成 GSAP 代码不属禁止用途；内部视频生产属允许用途。若未来把流水线做成对外销售的无代码编辑器，改用 anime.js v4（MIT）或取得书面同意。

## 4. 建议落地顺序（本轮不改现有项目）

1. Remotion 4.0.519 → 4.0.550，单帧 smoke render 确认 WebGL/WebGL2 与 `@remotion/media` API 无破坏。
2. 先接 `@remotion/effects` + `@remotion/luts` 做 10s A/B（A-roll 调色 + `lightLeak()`），验证质感增量与渲染耗时。
3. 按 3.1 配好 `components.json` / `tsconfig` / `remotion.config.ts`，装 3–4 个 Remocn 组件（`light-leak`、`rolling-number`、`caption-karaoke`、`animated-bar-chart`）做首镜 A/B。
4. GSAP SplitText 重做字幕与首镜文字段（先单镜，注意帧确定性）。
5. 二期再评估 R3F + postprocessing（片头/英雄镜头）与 librosa 自动卡点。

## 5. 需要用户决策的 License / 授权事项

- **Remotion 自身**：Remotion License（非 OSI），个人/非营利/≤3 员工营利组织免费；更大的营利组织需 Company License。`@remotion/effects`、`@remotion/media`、`@remotion/transitions` 同属此授权；升级不新增义务，但请确认当前主体适用档位。
- **GSAP**：商用免费但非开源、条款可被 Webflow 修订、禁无代码动画竞品。能接受即可用（已装）；不接受则换 anime.js v4（MIT，已装 4.5.0）。
- **音频**：Freesound API 仅非商业免费，商用需申请；素材逐条区分 CC0 / CC-BY / CC-BY-NC，杜绝 NC。建议主用 Kenney（CC0）与 Pixabay（Content License，免署名可商用，不得单独转售素材）。
- **字体**：系统字体（PingFang/微软雅黑）与来源不明的字体，商用前确认授权；优先 OFL 字体。
- **其他**：Remocn / Curvable / R3F / postprocessing / gl-transitions / OCIO 等 MIT/BSD/Zlib 可直接商用（保留声明）；`gl-transitions` 个别转场看文件头 license；`shadergradient` GitHub API 未识别 SPDX（npm 标 MIT），接入前核对 LICENSE；`vanta` 聚合 40+ 仓库需逐组件核对；Rive Editor、Lottie 素材、LUT 来源授权另计。

## 6. 来源链接（2026-12-18 核验）

- Remocn：https://github.com/Remocn/remocn ｜安装/组件表：https://remocn.dev/docs/getting-started/installation ｜llms.txt：https://remocn.dev/llms.txt ｜setup skill：`plugins/remocn/skills/setup/SKILL.md` ｜MCP：https://remocn.dev/mcp
- Remotion：https://github.com/remotion-dev/remotion ｜License：https://github.com/remotion-dev/remotion/blob/main/LICENSE.md ｜effects API：https://www.remotion.dev/docs/effects/api ｜lut()：https://www.remotion.dev/effects/lut ｜调色文档：https://www.remotion.dev/docs/color-correction ｜luts：https://www.remotion.dev/docs/luts ｜ThreeCanvas：https://www.remotion.dev/docs/three-canvas ｜resources：https://www.remotion.dev/docs/resources
- GSAP：https://github.com/greensock/GSAP ｜Standard License：https://gsap.com/community/standard-license/
- R3F 栈：https://github.com/pmndrs/react-three-fiber ｜https://github.com/pmndrs/react-postprocessing ｜https://github.com/pmndrs/postprocessing ｜https://github.com/pmndrs/drei ｜https://github.com/remotion-dev/template-three
- Curvable：https://github.com/Curvable/motion ｜npm 查询（404）：https://registry.npmjs.org/@curvable%2Fmotion
- video-shotcraft：https://github.com/Vincentwei1021/video-shotcraft
- gl-transitions：https://github.com/gl-transitions/gl-transitions
- 音频：https://github.com/librosa/librosa ｜Freesound API 条款：https://freesound.org/docs/api/terms_of_use.html ｜Freesound licenses FAQ：https://freesound.org/help/faq ｜Pixabay FAQ：https://pixabay.com/service/faq/ ｜Kenney：https://kenney.nl/assets
- 调色：https://ffmpeg.org/legal.html ｜https://ffmpeg.org/ffmpeg-filters.html ｜https://github.com/AcademySoftwareFoundation/OpenColorIO ｜https://github.com/mattdesl/glsl-film-grain
- 备选：https://github.com/ruucm/shadergradient ｜https://github.com/itsjwill/vanta ｜https://github.com/av/remotion-bits ｜https://github.com/juliangarnier/anime ｜https://github.com/motiondivision/motion ｜https://github.com/airbnb/lottie-web ｜https://github.com/rive-app/rive-react ｜https://github.com/Fats403/remotion-captions-kit ｜https://github.com/neutral-Stage/remotion-captioneer ｜https://github.com/RenderComp/free-remotion-templates ｜https://github.com/ali-abassi/remotion-templates
- npm 元数据：`registry.npmjs.org/<pkg>/latest`（@remotion/effects 4.0.550、@remotion/three 4.0.550、@remotion/luts 4.0.550 MIT、postprocessing 6.39.6 Zlib、@react-three/postprocessing 3.2.2 MIT、gsap 3.15.1、animejs 5.1.0 MIT、motion 15.0.3 MIT、remotion-bits 0.2.1 MIT）
