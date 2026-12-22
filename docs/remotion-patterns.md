# Remotion 可复用组件模式（淡背景板 / 环境动效 / 章节进度条 / 主播 PIP）

本页是经过 252 秒与 310 秒两条成片验证的可直接粘贴的 Remotion 组件模式（TSX），用来解决「底太死、画面不够丰富、缺少章节感、缺常驻主播」四类常见反馈，同时**不抢前景文字和字幕**。§6–§9 是 310 秒长片（实拍生活段 + 对照收尾）新增的模式与踩坑。

约定（按你的 talkcraft 工程改一下 import 即可）：

| 依赖 | 形状 | 说明 |
|---|---|---|
| `./shots` | `SHOTS: {id: string; from: number; frames: number}[]`、`TOTAL_FRAMES: number` | 分镜表；`from/frames` 单位为帧（30fps） |
| `./theme` | `C`（`line/text/cyan/magenta/green` 等色值）、`FONT`（`num` 等字体族） | 按项目主题替换 |
| `public/painter/*.jpg` | 960px 宽 JPG | 淡背景板用的插画/图片，见第 1 节压图命令 |
| `public/avatar-loop.mp4` | 3–10 秒循环人物视频 | 右下角常驻主播，用户提供或自绘 |

---

## 1. 淡动态背景板 `PainterBackdrop.tsx`

**作用**：用一组插画/照片（如 painter 风插画）做「会呼吸的底」，按分镜分段轮播，缓慢平移 + 极缓推近 + 1.8 秒交叉淡化，低透明度 `screen` 叠在深色幕底上。

**压图**（统一压到 960px JPG，天然柔化，体积小、渲染快）：

```powershell
# 单张；多张用 for 循环
ffmpeg -y -i p01.png -vf "scale='min(960,iw)':-2" -q:v 4 public/painter/p01.jpg
```

```tsx
// src/PainterBackdrop.tsx
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {SHOTS} from './shots';

const BY_SHOT: Record<string, string[]> = {
  s1_opening: ['p28.jpg', 'p24.jpg'],
  s2_2023: ['p16.jpg', 'p02.jpg', 'p15.jpg', 'p24.jpg'],
  s3_2024: ['p05.jpg', 'p08.jpg', 'p13.jpg'],
  s4_2025: ['p21.jpg', 'p19.jpg', 'p30.jpg', 'p06.jpg'],
  s5_2026: ['p04.jpg', 'p26.jpg', 'p29.jpg', 'p22.jpg', 'p20.jpg'],
  s6_ending: ['p06.jpg', 'p24.jpg', 'p28.jpg'],
};
const FADE = 1.8;      // 交叉淡化秒数
const BASE_OP = 0.60;  // 背景板最大不透明度：0.60 更明显/清新（用户嫌底太淡）；含蓄一点用 0.40–0.50

type Slot = {src: string; start: number; end: number; index: number};
const SLOTS: Slot[] = (() => {
  const out: Slot[] = [];
  for (const shot of SHOTS) {
    const imgs = BY_SHOT[shot.id] ?? ['p24.jpg'];
    const from = shot.from / 30;
    const dur = shot.frames / 30;
    imgs.forEach((src, i) => {
      out.push({src, start: from + (dur * i) / imgs.length, end: from + (dur * (i + 1)) / imgs.length, index: out.length});
    });
  }
  return out;
})();

export const PainterBackdrop: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  let idx = SLOTS.findIndex((s) => t < s.end);
  if (idx < 0) idx = SLOTS.length - 1;
  const cur = SLOTS[idx];
  const prev = idx > 0 ? SLOTS[idx - 1] : null;
  const opCur = idx === 0 ? 1 : Math.min(1, Math.max(0, (t - cur.start) / FADE));

  const layer = (slot: Slot, opacity: number) => {
    const p = Math.min(1, Math.max(0, (t - slot.start) / (slot.end - slot.start + FADE)));
    const dir = slot.index % 2 === 0 ? 1 : -1;
    const tx = dir * (p - 0.5) * 96;   // 左右缓移
    const ty = 14 - p * 28;            // 轻微上下漂移
    const sc = 1.12 + p * 0.08;        // 极缓推近
    return (
      <AbsoluteFill key={slot.index} style={{opacity, mixBlendMode: 'screen'}}>
        <Img
          src={staticFile('painter/' + slot.src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: 'center 34%',
            transform: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${sc.toFixed(3)})`,
            filter: 'saturate(1.14) brightness(1.06)',
          }}
        />
      </AbsoluteFill>
    );
  };

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {prev && t - cur.start < FADE ? layer(prev, BASE_OP * (1 - opCur)) : null}
      {layer(cur, BASE_OP * opCur)}
      {/* 中心与底栏压暗，保证卡片/字幕可读 */}
      <AbsoluteFill
        style={{
          background: [
            'radial-gradient(1150px 760px at 50% 44%, rgba(18,25,62,0.30), rgba(18,25,62,0.08) 62%, rgba(18,25,62,0) 100%)',
            'linear-gradient(180deg, rgba(14,20,52,0.22) 0%, rgba(14,20,52,0.04) 26%, rgba(14,20,52,0.10) 58%, rgba(10,15,42,0.58) 100%)',
          ].join(','),
        }}
      />
    </AbsoluteFill>
  );
};
```

> 调参：背景太抢 → 降 `BASE_OP` 或加深压暗层；**用户嫌背景板太暗/看不清 → `BASE_OP` 提到 0.60、`brightness(1.06)`、压暗层照上面减淡，同时把 `Environment.tsx` 的幕底色提亮（如深海军蓝 `#142B5C` → `#244C7A`）并减弱暗角**；换图只改 `BY_SHOT`（每个分镜 2–5 张，按该分镜时长均分）；不存在的 shot id 回退到 `p24.jpg`。

---

## 2. 环境动效 `AmbientLayer`（旋转光束 + 漂浮光斑 + 偶尔流星）

**作用**：在幕底和前景之间加一层极轻的全片环境动效，避免「单色死底」。全部由帧号确定性计算（无随机、可重复渲染）。

```tsx
// 可并入 src/Environment.tsx
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

const BOKEH_COLORS = ['#5CEBFF', '#45F2D6', '#A594FF', '#FF7BD6', '#FFE1A8'];
const prnd = (i: number, s: number) => {
  const x = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453;
  return x - Math.floor(x);
};
const BOKEH = Array.from({length: 30}, (_, i) => ({
  x: prnd(i, 1) * 100,
  y: prnd(i, 2) * 100,
  sp: 0.5 + prnd(i, 3) * 1.1,
  sw: 0.25 + prnd(i, 4) * 0.5,
  size: 8 + prnd(i, 5) * 38,
  c: BOKEH_COLORS[i % 5],
  ph: prnd(i, 6) * 6.283,
  op: 0.10 + prnd(i, 7) * 0.24,
}));

export const AmbientLayer: React.FC = () => {
  const t = useCurrentFrame() / 30;
  const cyc = 8.5;                 // 每 8.5s 一颗流星
  const lt = t % cyc;
  const starK = lt < 0.9 ? lt / 0.9 : -1;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
      {/* 缓慢旋转的 conic 光束 */}
      <AbsoluteFill
        style={{
          background:
            'conic-gradient(from 0deg at 78% -12%, transparent 0deg, rgba(92,235,255,0.10) 18deg, transparent 40deg, rgba(255,123,214,0.09) 62deg, transparent 84deg, rgba(255,225,168,0.08) 104deg, transparent 126deg)',
          transform: `rotate(${(t * 1.6).toFixed(2)}deg) scale(1.7)`,
          mixBlendMode: 'screen',
          opacity: 0.9,
        }}
      />
      {/* 漂浮光斑 */}
      {BOKEH.map((b, i) => {
        const y = (((b.y - t * b.sp) % 100) + 100) % 100;
        const x = b.x + Math.sin(t * b.sw + b.ph) * 4.5;
        const tw = 0.55 + 0.45 * Math.sin(t * (0.7 + (i % 5) * 0.17) + b.ph);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: `${x.toFixed(2)}%`,
              top: `${y.toFixed(2)}%`,
              width: b.size,
              height: b.size,
              borderRadius: '50%',
              background: `radial-gradient(circle, ${b.c} 0%, rgba(0,0,0,0) 70%)`,
              opacity: b.op * tw,
              mixBlendMode: 'screen',
              transform: 'translate(-50%, -50%)',
            }}
          />
        );
      })}
      {/* 偶尔一颗流星 */}
      {starK >= 0 ? (
        <div
          style={{
            position: 'absolute',
            left: `${(88 - starK * 70).toFixed(2)}%`,
            top: `${(4 + starK * 34).toFixed(2)}%`,
            width: 240,
            height: 3,
            borderRadius: 3,
            background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.85) 75%, rgba(255,244,220,1))',
            transform: 'rotate(26deg)',
            opacity: Math.sin(Math.PI * starK) * 0.7,
            boxShadow: '0 0 18px rgba(255,244,220,0.8)',
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
```

挂载顺序（`src/Environment.tsx`）：`<Backdrop kind="mesh-flow-dark" />` → `<PainterBackdrop />` → 彩色柔光 washes → `<AmbientLayer />` → 暗角。

---

## 3. 顶部章节进度条 `ChapterRail`

**作用**：顶部 5px 流光进度条 + 分镜刻度 + 发光播放头；不占任何内容区，让长视频有章节感。

```tsx
// 可并入 src/Environment.tsx
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {SHOTS, TOTAL_FRAMES} from './shots';

export const ChapterRail: React.FC = () => {
  const f = useCurrentFrame();
  const p = Math.min(1, Math.max(0, f / TOTAL_FRAMES));
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: '100%', height: 5, background: 'rgba(255,255,255,0.10)'}}>
        <div
          style={{
            height: '100%',
            width: `${(p * 100).toFixed(2)}%`,
            background: 'linear-gradient(90deg, #45F2D6, #5CEBFF, #A594FF, #FF7BD6, #FFE1A8)',
            boxShadow: '0 0 14px rgba(165,148,255,0.85)',
          }}
        />
      </div>
      {SHOTS.map((s, i) =>
        i === 0 ? null : (
          <div
            key={s.id}
            style={{
              position: 'absolute',
              left: `${((s.from / TOTAL_FRAMES) * 100).toFixed(2)}%`,
              top: 0,
              width: 2,
              height: 11,
              background: 'rgba(255,255,255,0.42)',
            }}
          />
        ),
      )}
      <div
        style={{
          position: 'absolute',
          left: `calc(${(p * 100).toFixed(2)}% - 7px)`,
          top: -5,
          width: 14,
          height: 14,
          borderRadius: '50%',
          background: '#FFF4DC',
          boxShadow: '0 0 14px #FFE1A8, 0 0 26px #A594FF',
        }}
      />
    </AbsoluteFill>
  );
};
```

挂载：在 `src/Main.tsx` 里放在 `<Transitions />` **之后**（盖在转场之上），`<ChapterRail />`。`TOTAL_FRAMES` 必须等于 `<Composition durationInFrames>`，改片长时一起改。

---

## 4. 常驻主播 PIP `HostPip.tsx`（圆形遮罩 + 渐变环 + 铭牌 + 跳动音柱）

**作用**：右下角 0 帧到片尾常驻循环人物视频，像主播在讲解；铭牌 + 直播点 + 4 根音柱让静态头像「活」起来。

- **循环播放用 `@remotion/media` 的 `<Video loop muted>`**（Remotion 自带的 `OffthreadVideo` 没有 `loop` prop，写了也不循环；项目没装就先 `npm i @remotion/media`）。
- 1080p 位置：`left 1550 / top 690 / size 344`，与底部字幕（右缘约 1510）错开；其他分辨率按比例缩放。

```tsx
// src/HostPip.tsx
import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {Video} from '@remotion/media';
import {C, FONT} from './theme';

export const PIP_LEFT = 1550;
export const PIP_TOP = 690;
export const PIP_SIZE = 344;

export const HostPip: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const float = Math.sin(t * 1.15) * 6;
  const livePulse = 0.55 + 0.45 * Math.sin(t * 4.2);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: PIP_LEFT, top: PIP_TOP + float, width: PIP_SIZE, height: PIP_SIZE}}>
        {/* 外发光 */}
        <div
          style={{
            position: 'absolute',
            inset: -26,
            borderRadius: '50%',
            background:
              'radial-gradient(circle, rgba(165,148,255,0.5) 0%, rgba(255,123,214,0.22) 46%, rgba(92,235,255,0.10) 62%, transparent 72%)',
            filter: 'blur(8px)',
          }}
        />
        {/* 彩色渐变描边环 */}
        <div
          style={{
            position: 'absolute',
            inset: -5,
            borderRadius: '50%',
            background: 'conic-gradient(from 210deg, #5CEBFF, #45F2D6, #A594FF, #FF7BD6, #FFE1A8, #5CEBFF)',
            boxShadow: '0 6px 26px rgba(6,10,38,0.55), 0 0 44px rgba(165,148,255,0.5)',
          }}
        />
        {/* 圆形遮罩里的循环头像 */}
        <div
          style={{
            position: 'absolute',
            left: 3,
            top: 3,
            width: PIP_SIZE - 6,
            height: PIP_SIZE - 6,
            borderRadius: '50%',
            overflow: 'hidden',
            background: '#1A2352',
            border: '3px solid rgba(247,249,255,0.88)',
            boxShadow: 'inset 0 0 24px rgba(8,12,40,0.45)',
          }}
        >
          <Video
            src={staticFile('avatar-loop.mp4')}
            loop
            muted
            objectFit="cover"
            style={{width: '100%', height: '100%', objectPosition: '50% 42%'}}
          />
        </div>
        {/* 讲解铭牌：直播点 + 名字 + 4 根音柱 */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            bottom: -18,
            transform: 'translateX(-50%)',
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            padding: '8px 20px',
            borderRadius: 999,
            background: 'linear-gradient(170deg, rgba(30,40,96,0.92), rgba(13,19,52,0.94))',
            border: `1px solid ${C.line}`,
            boxShadow: '0 8px 22px rgba(4,8,28,0.55)',
            whiteSpace: 'nowrap',
          }}
        >
          <span
            style={{
              width: 12,
              height: 12,
              borderRadius: '50%',
              background: C.green,
              boxShadow: `0 0 ${8 + 8 * livePulse}px ${C.green}`,
              opacity: 0.65 + 0.35 * livePulse,
            }}
          />
          <span style={{fontFamily: FONT.num, fontSize: 25, fontWeight: 800, letterSpacing: 1.5, color: C.text}}>YourName</span>
          <span style={{display: 'inline-flex', alignItems: 'flex-end', gap: 3, height: 20}}>
            {[0, 1, 2, 3].map((i) => (
              <span
                key={i}
                style={{
                  width: 3,
                  height: 5 + 13 * Math.abs(Math.sin(t * 5.2 + i * 1.25)),
                  borderRadius: 2,
                  background: i % 2 === 0 ? C.cyan : C.magenta,
                  opacity: 0.9,
                }}
              />
            ))}
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
```

---

## 5. 接入与验收

- 把 `PainterBackdrop`、`AmbientLayer`、`ChapterRail` 并入 `Environment.tsx`；`ChapterRail` 在 `Main.tsx` 里挂在 `<Transitions />` 之后；`HostPip` 保持挂载在最上层。
- 改完先 `npx tsc --noEmit`，再只渲 1 帧或 3 秒预览抽帧核对（不要直接全片渲染）：
  - 背景板可见但不糊字，字幕/卡片对比度足够
  - 右上角进度条贴顶、刻度对齐分镜切换点
  - PIP 在右下角不压字幕、铭牌名字正确、音柱在动
- 重排配音时间轴（`tools/audio_rework.py`）后，`SHOTS` / `TOTAL_FRAMES` 变了，这些组件会自动跟随；但场景里写死的 `at(...)` 锚点仍需手工同步。

---

## 6. 真实素材轮播 `S7Life`（OffthreadVideo + trimBefore + 交叉淡入）

**作用**：结尾情绪段把用户的实拍/生成生活片段（如 7 段 × ~3s）全屏轮播，字幕 / PIP / 章节条仍由外层负责。每个素材按词锚切一个 `<Sequence>`。

- 素材自带片头水彩/白闪时用 `trimBefore={60}`（2.0s）跳过最宽的开场（新版 Remotion 把 `startFrom` 改名 `trimBefore`，旧名仍可用但会告警）
- **后一段单层淡入盖住前一段**（前一段不淡出），避免两层同时降到 50% 透出黑底
- `<OffthreadVideo muted>` 只取画面；Ken Burns：`scale 1.06→1.12` + 奇偶交替横移
- 末段最后 10 帧淡出；每段起点 `whoosh 0.14`；左上 `01 / 07` + 场景短句 pill，底部渐变遮罩托字幕

```tsx
// 每段一层：外层 Sequence 控制起止，内层用帧号做淡入与推拉
<Sequence key={src} from={startF} durationInFrames={hold + (isLast ? 0 : 12)}>
  <ClipLayer idx={idx} src={src} hold={hold} fadeOut={isLast} />
</Sequence>

const ClipLayer: React.FC<{idx: number; src: string; hold: number; fadeOut: boolean}> = ({idx, src, hold, fadeOut}) => {
  const f = useCurrentFrame();
  const p = Math.min(1, Math.max(0, f / Math.max(1, hold)));
  const op = Math.min(1, f / 12) * (fadeOut ? 1 - Math.min(1, Math.max(0, (f - (hold - 10)) / 10)) : 1);
  const scale = 1.06 + 0.06 * p;
  const dx = (idx % 2 === 0 ? 1 : -1) * 14 * (p - 0.5);
  return (
    <AbsoluteFill style={{opacity: op, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${scale}) translateX(${dx}px)`}}>
        <OffthreadVideo src={staticFile(src)} muted trimBefore={60} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

> 校验：`最长段帧数 + trimBefore ≤ 素材总帧数`；每段起点来自 `makeAnchors(段号, shot.from)`，不要手敲秒数。

---

## 7. 对照卡 + 逐词高亮 `Marked`（`S8Finale`）

**作用**：把「AI 做得到 vs 真实生活」写成 3 行对照；左卡冷色（AI 侧），右卡暖色（真实侧），中间 `≠` 徽章在右卡出现时弹入；长句里被念到的关键词随词锚点亮。

```tsx
// 主文案按词锚分段：念到的词从 C.text 渐变到 C.gold + 轻弹 + 暖光
const Marked: React.FC<{f: number; main: string; marks: {text: string; at: number}[]; size: number}> = ({f, main, marks, size}) => {
  const parts: React.ReactNode[] = [];
  let rest = main;
  let key = 0;
  while (rest.length > 0) {
    let next: {idx: number; m: {text: string; at: number}} | null = null;
    for (const m of marks) {
      const idx = rest.indexOf(m.text);
      if (idx >= 0 && (next === null || idx < next.idx)) next = {idx, m};
    }
    if (!next) { parts.push(<span key={key++}>{rest}</span>); break; }
    if (next.idx > 0) parts.push(<span key={key++}>{rest.slice(0, next.idx)}</span>);
    const on = Math.min(1, Math.max(0, (f - next.m.at) / 5));
    parts.push(
      <span key={key++} style={{color: `rgb(${Math.round(247 - (247 - 255) * on)},${Math.round(249 - (249 - 196) * on)},${Math.round(255 - (255 - 107) * on)})`,
        background: `rgba(255,196,107,${0.3 * on})`, borderRadius: 10, padding: '0 6px', margin: '0 2px', display: 'inline-block'}}>
        {next.m.text}
      </span>,
    );
    rest = rest.slice(next.idx + next.m.text.length);
  }
  return <span style={{fontFamily: FONT.cn, fontWeight: 800, fontSize: size, lineHeight: 1.25, whiteSpace: 'nowrap'}}>{parts}</span>;
};
```

- 循环背景同样用 `@remotion/media` 的 `<Video src={staticFile('life/xx.mp4')} loop muted objectFit="cover" />`，再压 `brightness(0.42)` + 深色/暖色渐变，文字才立得住
- 布局避开右下 PIP：对照卡只占 `x 96–1436`（PIP 在 1550 起），行动卡两列 660×166；金句统一 `top ≤ 640`
- 幕间切换：每幕整层 `opacity + translateY` 淡出后再挂下一幕；首段转场在 `aFast - 14` 开始淡出，不与下一幕叠字

---

## 8. 首镜前后反差钩子 `PhaseHook`

- 开头 4–7 秒做「四年前（新奇玩具） VS 四年后（替你上班 / 写代码 / 剪视频）」左右卡，VS 徽章居中，三连逐条砸入，再整体退出接 2027 开场
- 退场时机必须晚于最后一条落地的词锚：`HOOK_OUT = A('剪视频') + 12` 后再淡出；下一段 `PhaseA` 用 `startF` 在 2027 第一字落地前 ~16 帧入场（`startF = D_FRAMES[0] - 16`），避免钩子提前淡出或两段叠字
- 钩子段独立成 `s1hook.tsx`，PhaseA 只多接一个可选 `startF` 参数，不动原有时序

---

## 9. 长片收尾与交付踩坑

- **BGM 短于成片**：v2.5 起 `sop.py montage` 用 `-stream_loop -1` 自动循环铺满（旧写法 `amix duration=first` 会在 BGM 结束时截断人声）；想接缝听不出断点，可先用 ffmpeg `acrossfade=d=4` 把原曲延长到 ≥ 成片时长再 `sop.py bgm`
- **核对 BGM 可闻**：在 `cues.json` 里找旁白停顿间隙，原声轨几乎静音（< −55 dB）而混音仍有 −25 ~ −20 dB 电平即正常；成片 `-14.0 LUFS`、`max_volume ≤ −1 dB`
- **台词同步文本**：`python tools/timed_script.py <run目录>` 生成《台词同步文本.txt》（段落时间轴 + 逐句字幕时间码）
- **改稿后的锚点重排**：台词或语速变化后按「重跑 voice → ASR → timing → SHOTS 帧数 → Root.tsx durationInFrames → 各年场景锚点」顺序改，锚点用旧字序脚本核对，不要肉眼改秒数
