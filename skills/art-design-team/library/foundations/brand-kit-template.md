# 品牌手册与 Design Token 模板

给新品牌或补齐规范的既有品牌用。交付时按项目范围删减，未确认项单列，不替客户编造注册号或授权。

## 微型 VI 交付清单

1. **标志资产**：横排、竖排、单色（纯黑/纯白）、反白、简化小图标（favicon / 头像），各留可编辑矢量 SVG 与透明 PNG。
2. **净空与最小尺寸**：以标志自身某个可测部件（如首字高度或图形宽度）定安全边距；用真实导航高度、移动端头像圆裁和 16 px / 32 px 实测确定最小可用尺寸。
3. **颜色角色**：区隔主色、强调色、表面/底色、正文、次要文字、边框和状态色（成功/警告/错误/信息）。给出 sRGB Hex 与对应 OkLCh/对比度实测结果；印刷项目另注目标 CMYK/专色依据。
4. **字阶与回退**：品牌标题字与界面正文字分开说明；写清中英混排回退链、字重、行距、等宽数字（`tabular-nums`）适用位置。
5. **辅助图形与影像口径**：明确切角、线条粗细、圆角、图标笔画宽、摄影光向/色温及禁用场景。
6. **正误应用对照**：至少 1 组正确与错误示例（拉伸、低对比、侵占净空、误用底色）。

## Design Token 命名规范

以“角色”命名，不用外观词（如不用 `brand-blue`，用 `color-accent`）：

```css
:root {
  /* Color roles */
  --color-bg: #FFFFFF;
  --color-surface: #F5F6F8;
  --color-text: #111111;
  --color-text-muted: #525866;
  --color-border: #D9DDE3;
  --color-accent: #0A58CA;
  --color-accent-contrast: #FFFFFF;
  --color-danger: #B42318;
  --color-success: #067647;

  /* Type scale */
  --font-display: "Fraunces", "Noto Serif SC", serif;
  --font-sans: "Instrument Sans", "Noto Sans SC", system-ui, sans-serif;
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.25rem;
  --text-xl: 1.75rem;
  --text-2xl: 2.5rem;

  /* Spacing & radius */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;
  --space-12: 48px;
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 16px;
}
```

跨端（Figma / iOS / Android / Web）需要同步时，导出同结构的 JSON 令牌，命名保持语义一致。

## SVG 优化与小尺寸实测

使用 `svgo` 清理冗余元数据，再用本技能脚本出多尺寸、多底色及圆形头像验证板，并核对配色 WCAG 2.2 对比度（不四舍五入）：

```powershell
svgo logo.svg -o logo.min.svg
python -B -X utf8 "$HOME/.codex/skills/art-design-team/scripts/visual_tools.py" brandcheck logo.min.svg out/brand --colors "#111111,#FFFFFF,#0A58CA"
```

查看 `out/brand/mark-check.png` 与 `out/brand/contrast-matrix.md`：
- 16 px / 32 px 下字腔是否堵死、细线是否断开。
- 64 px 圆形裁切是否切到关键笔画。
- 正文与底色 ≥ 4.5:1，大字与非文本控件边界 ≥ 3.0:1。

## 常用可商用中文字体速查

入库或随产品打包前，**必须回到上游仓库或官方页面核对最新版本许可全文及署名要求**，不得仅凭本表下结论。

| 字体 | 风格与适用 | 常见许可类型 | 核对要点 |
|---|---|---|---|
| Noto Sans SC / 思源黑体 | 中性无衬线，界面、参数、长文 | SIL OFL 1.1 | 原包较大（约 17 MiB），网页按需子集化，保留 OFL 全文与字体名 |
| Noto Serif SC / 思源宋体 | 人文衬线，品牌引语、专题标题 | SIL OFL 1.1 | 细横在小字号和手机低亮屏易断，先做实际尺寸测试 |
| 霞鹜文楷（LXGW WenKai） | 柔和楷意，人文、书店、笔记 | SIL OFL 1.1 | 检查与拉丁字母的基线与字面比例 |
| 得意黑（Smiley Sans） | 窄体微斜，海报、活动标题 | SIL OFL 1.1 | 仅适合大字号短标题，不用于长正文或小字表格 |
| 阿里巴巴普惠体 / 站酷系列 | 商业展示或界面无衬线 | 各自免费商用协议 | 区分个人/企业、内嵌/转曲/二次分发边界，按官方最新条款核实 |

网页上线前可用 `fonttools` 的 `pyftsubset` 按页面实际字符裁剪中文字体，避免整包拖慢首屏。
