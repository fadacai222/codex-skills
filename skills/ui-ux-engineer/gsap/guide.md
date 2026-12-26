# GSAP 动效

品牌官网、产品页、发布页、作品集、落地页和活动页默认带动效，用 GSAP 实现，无需等用户点名，也无需项目事先装过。网页默认设计[持续光效与循环](../../art-design-team/library/web-motion/index.md)。后台、表单、表格、支付和查询将轻量循环限制在非操作区，重要状态保持稳定。用户指定静态、暂停和系统减少动态时尊重选择。项目已选定其他动效库时沿用。用户明确要静态时不加。

已有 [Impeccable 动效](../impeccable/reference/animate.md)和[滚动与自动呈现](../references/web/corporate.md#滚动与自动呈现)管取舍与节奏，本篇管实现。“现有技术能表达就不加依赖”适用于单个悬停或淡入。一页有编排、滚动触发或布局重排时，直接用 GSAP。

## 先定三处，再写代码

1. **主画面**　全页最值得记住的一次变化。来自产品、工艺或内容本身，说得出起点、终点和看懂了什么。
2. **两三处承接**　段落入场、场景展开、数据落定。同页换两种以上手法，不能每段都从下方淡入。
3. **操作反馈**　顶栏收放、筛选重排、选中与悬停。短、可打断。

交付时用一张小表列出：位置、触发、动什么、时长、手机与减少动态时怎样。验收录下入场后无人操作的一整轮以及接缝。只有入场、滚动、悬停或内容轮播都算没做完。

## 装上

```bash
npm install gsap        # React 再加 @gsap/react
```

全部插件都在公开的 `gsap` 包里，免费商用，无需会员、令牌或私有源。静态站从 `node_modules/gsap/dist/` 取所需 `*.min.js` 放进项目并保留文件头声明，按 gsap、插件、页面脚本的顺序引入，避免线上依赖外部 CDN。版本锁定在项目里。只有一类用途受限：拿 GSAP 去做与 Webflow 竞争的可视化动画搭建工具，遇到时先看[许可](https://gsap.com/licensing/)。

## 配方

[recipes.js](recipes.js) 是实测过的可用代码，HTML 结构写在每段注释里。挑需要的函数，改节奏和选择器，删掉没用的部分。

| 想要的效果 | 函数 | 适合 |
|---|---|---|
| 标题按行升起，主图收稳，说明与按钮跟上 | `hero` | 首屏 |
| 小画幅扩成完整场景，文字随后落位 | `scene` | 案例、工艺、实景 |
| 画面停住，文字滚过时换图 | `story` | 产品结构、流程、前后对比 |
| 同屏卡片错开入场 | `reveal` | 业务、案例列表 |
| 图片在画框里缓慢位移 | `depth` | 全幅影像 |
| 数字落到真实值 | `count` | 有依据的业绩与参数 |
| 下滑收起、回滚恢复 | `header` | 固定顶栏 |
| 筛选后卡片滑到新位置 | `filter` | 作品集、商品列表 |

还要更多手法时查片段库：在本技能目录运行 `python -B -X utf8 ui-ux-pro-max/scripts/search.py "page transition" --domain gsap -n 2`。片段只当起点，照下节补齐清理与减少动态。

## 必须守住

- **默认可见。** HTML 与 CSS 写完整终态，隐藏只由脚本设置。首屏要防闪时在 `<head>` 内联下面两行，超时自动放行。
- **中文拆行。** SplitText 靠空格找断点，中文标题直接拆行会变成一整块。沿用配方里的 `CHINESE`。逐字动画只用于很短的标题。
- **不劫持滚动。** 默认不用 ScrollSmoother、强制吸附或整屏翻页，`pin` 加长空白行程也不用。到位触发、自行播完。`scrub` 只给景深和需要精确对应的过程。
- **动 `x`、`y`、`scale`、`rotation`、`opacity`、`clipPath`。** 不动宽高、边距和 `top/left`。含链接的内容用 `opacity`，`autoAlpha` 会让它失去键盘焦点。
- **减少动态。** 位移动画放进 `gsap.matchMedia()` 的 `no-preference` 条件，关掉时直接是终态，状态切换仍要看得出。
- **清理。** React 用 `useGSAP` 加 `scope`，Vue 与 Svelte 在卸载时 `revert()`。图片、字体或异步内容改变高度后 `ScrollTrigger.refresh()`。上线前去掉 `markers`。

```html
<script>if(matchMedia('(prefers-reduced-motion: no-preference)').matches){document.documentElement.classList.add('motion-wait');setTimeout(()=>document.documentElement.classList.remove('motion-wait'),2500)}</script>
<style>.motion-wait:not(.motion-ready) [data-hero]{visibility:hidden}</style>
```

节奏起点：反馈 0.15–0.3 秒，布局变化 0.4–0.6 秒，入场 0.7–1.2 秒，组内错开 0.06–0.12 秒且总延迟不过半秒。入场用 `power3.out` 或 `expo.out`，画幅变化用 `power3.inOut`，`bounce` 与 `elastic` 只给确有弹性的物体。

## 按需查官方资料

一次只读一份：[基础与缓动](references/gsap-core.md) · [时间线](references/gsap-timeline.md) · [滚动触发](references/gsap-scrolltrigger.md) · [插件（SplitText、Flip、DrawSVG、MorphSVG、Draggable 等）](references/gsap-plugins.md) · [React](references/gsap-react.md) · [Vue、Nuxt、Svelte](references/gsap-frameworks.md) · [性能](references/gsap-performance.md) · [工具函数](references/gsap-utils.md)

滚动触发一篇的横向滚动示例有误：`Max.max` 应为 `Math.max`，按像素算的位移应写 `x: () => Math.min(0, innerWidth - el.offsetWidth)` 而非 `xPercent`，触发器还要加 `scrub: true` 与 `invalidateOnRefresh: true`。

## 验收

在浏览器里真的滚一遍，静态截图不能证明动效。

- 不点击从首屏滑到页脚，再快速掠过、反向回看、从页中刷新。没有空白、首帧跳变或重复播放。
- 用 `impeccable motion-capture` 或录屏留正常与减少动态两版，手机宽度再看一次。控制台无 GSAP 警告。
- 连点筛选、中途切页，状态正确，没有残留触发器。
- 反馈“看不到动效”时先查系统设置：Windows 的“设置 › 辅助功能 › 视觉效果 › 动画效果”关闭后，网页会按减少动态显示终态。

来源：[GSAP 官方技能](https://github.com/greensock/gsap-skills)，提交 `aed9cfd`，[MIT](LICENSE)。`references/` 为原文，仅改文件名。配方在 GSAP 3.15.1 与 Chromium 实测。GSAP 本体另按其标准许可使用。
