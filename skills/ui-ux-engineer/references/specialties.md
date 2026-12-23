# 设计场景与工具

## 资讯阅读

资讯和阅读工具默认方便扫读、核实来源和收藏。首屏直接显示多条内容，系统无衬线字体，标题、来源和时间对齐，详情按需展开。除非用户指定，避免杂志封面、巨幅题图、印刷衬线大标题或暖纸底配朱红版画的组合。

## 本地检索

在项目目录调用技能内的[检索器](../ui-ux-pro-max/scripts/search.py)。以下是安装在 `~/.codex/skills/` 时的 Windows 示例，其他位置按当前 SKILL.md 所在目录定位脚本。每次选一条，默认只读。

```powershell
$search = Join-Path $HOME '.codex\skills\ui-ux-engineer\ui-ux-pro-max\scripts\search.py'
python -B -X utf8 $search "弹窗关闭后恢复焦点" --domain ux -n 1
python -B -X utf8 $search "keyboard focus" --stack wpf -n 1
```

单项问题先查一个领域。核对首条是否匹配目标动作和平台，中文无匹配或偏题时用简短英文术语改写一次，如 `dialog focus return`。需要框架实现细节再查 `--stack`。只有确定整体视觉方向时用 `--design-system`。领域、技术栈、预览和导出参数按需查[知识库指南](../ui-ux-pro-max/guide.md)。沿用已有设计，保存前确认结果适合项目。

## 外部设计工具

先按交付目标选一条路径，读取当前会话对应技能。已确认设计直接沿用。

- **Product Design**　体验评审用 `product-design:audit`，按关键步骤截图判断。探索方向用 `product-design:ideate`。从图片或网址实现原型用 `product-design:image-to-code` 或 `product-design:url-to-code`。原型与正式实现分别验收。
- **Mobbin**　需要真实产品参考时读 Mobbin 的 `search`。用通用操作词，按流程、单屏或局部选择 `search_flows`、`search_screens` 或 `search_sections`。基于参考改版用 `redesign-screen`。说明参考解决的问题，适配本项目组件和数据。
- **Figma**　实现设计稿读 `figma:figma-design-to-code`，定位节点、变量、组件与截图。写入时用 `figma:figma-use` 并按目标搭配 `figma:figma-generate-design`、`figma:figma-generate-library` 或 `figma:figma-add-prototyping`。SwiftUI 转换另读 `figma:figma-swiftui`。
