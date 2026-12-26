# 分层视差站｜点名并同意花费后才启用

把每一幕拆成远景、中景、近景三层 4K 图，随滚动以不同速度移动。流程和脚本来自 [google-gemini/demolab](https://github.com/google-gemini/demolab) 的 nano-banana-parallax（提交 19edd06，[Apache-2.0](upstream/LICENSE)），原文除文件改名外未动。

## 启用条件

两条都满足才往下做，任一条不满足就按原有网站流程走，也不读 upstream 里的文件。

1. 用户点名要分层视差站，或在听过介绍后选了它。只说“做个官网”“要有滚动效果”不算。
2. 用户看过本项目的费用估算并同意。估算写明幕数、每幕层数、总张数、单价、合计和重抽上限。上一个项目的同意不能沿用。

费用按“幕数 × 层数 × 单价”算。2026-12-26 查到的 4K 单价约 0.113 美元，5 至 6 幕、每幕三层共 15 至 18 张，约 1.7 至 2.0 美元，不含重抽。报价前重查 [Gemini API 价格](https://aistudio.google.com/docs/pricing)。每次调用都计数，重抽也算，到上限就停下来问。

## 与本团队规则冲突时

以本团队为准，upstream 只补出图、分层和取景的做法。

| upstream 的写法 | 这里怎么做 |
| --- | --- |
| 直接规划并做完整站 | 按[首屏确认](../../SKILL.md#重要网站的交接)先交两版首屏让用户选，再生成其余各幕。用户要求直接做完整站或方向已确认时跳过选稿。样稿优先用现有素材，需要生图时用 1K，计入张数 |
| 画面只随滚动和指针变化 | 每一幕另设[持续光效或循环动效](../web-motion/index.md)，停止滚动后仍看得到变化，并提供暂停和减少动态 |
| 开场隐藏全部导航 | 有登录、购买、下载或预约等主操作时，开场就保留入口 |
| 自行撰写亲切口吻的文案 | 用文案设计师的定稿 |
| 用 `--ref` 传参考图 | 图片会上传到 Google。默认只传本流程生成的底图，用户的产品图和照片须另得同意 |

## 准备

- 需要 Node.js 22 以上和用户自己的付费 Gemini API key。key 由用户设为环境变量 `GEMINI_API_KEY`，不在对话里索取，不写进代码、命令行参数、日志和 OPC 记录。
- 依赖装在技能目录外：

```powershell
$TOOL = "$HOME\.codex\skill-tools\parallax"
New-Item -ItemType Directory -Force $TOOL | Out-Null
Copy-Item "$HOME\.codex\skills\art-design-team\library\parallax\upstream\scripts\*" $TOOL
npm ci --prefix $TOOL
Push-Location $TOOL; npx playwright install chromium; Pop-Location
```

## 分工

1. 总监定幕次和主角，视觉资产设计师按[取景与分层](upstream/guide.md)出图，提示词参考[配方](upstream/references/prompt-recipes.md)。upstream 里的 `{skill_dir}/scripts` 换成上面的 `$TOOL`。先出一幕三层，确认透视、光向和接地都对，再做其余各幕。
2. 动效设计师定滚动映射、转场和每幕的持续动态，UI/UX 实现。
3. 用 `qa_capture.mjs` 查各滚动位置的截图和文字对比度，页面须按 upstream 第 5 节预留截图参数。再用 `record_motion.py` 录静置循环，交独立审稿。

交付时报告实际调用次数和按单价折算的花费。
