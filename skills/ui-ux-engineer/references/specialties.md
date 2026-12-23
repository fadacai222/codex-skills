# 设计场景与工具

脚本相对当前 `ui-ux-engineer/SKILL.md` 所在目录定位。PowerShell 示例中 `$ui` 为该目录，按实际安装位置赋值，命令按需选一条。

## 资讯阅读

资讯和阅读工具默认方便扫读、核实来源和收藏。首屏展示多条内容，系统无衬线字体，标题、来源和时间对齐，详情按需展开。除非用户指定，避免杂志封面、巨幅题图、印刷衬线大标题或暖纸底配朱红版画的组合。

## Lucian 交互组件

[离线图库](../lucian/gallery.zip)含 480 个组件。[检索器](../lucian/lookup.py)只需 Python 3 标准库。

```powershell
$lucian = Join-Path $ui 'lucian/lookup.py'
python -B -X utf8 $lucian "上传失败重试" -n 1
python -B -X utf8 $lucian "https://uxui.skyagentai.xyz/#075"
python -B -X utf8 $lucian 75 --part js
```

- 先明确要改善的动作。重复装饰直接删减。中文可连写，先取一条，不确定时省略 `-n 1` 看至多三条。按触发、反馈和恢复路径选。分项参考只说明局部行为，例如下拉多选沿用项目选择器，单选示例不能代替多选。无合适项时沿用原方案。
- 指定编号或链接直接读取，缺号核对原链接。方案优先用摘要，实施复用已选编号，按需取 `--part html`、`css`、`js` 或 `code`。共享主题用 `tokens`。体验原例用 `--preview 新文件.html`。用户指定多项时按要求处理。
- 保留原控件、事件、数据和可访问性语义。`--ux-*` 映射到项目主题，样式限于组件。演示进度换成真实状态。上传仅有开始与结束事件时，先显示进行中，收到成功响应才完成。
- 原生端借用交互行为。iOS、Android 用系统控件的焦点与读屏语义，桌面端保留键盘导航和窗口状态。按需验证窄屏、明暗主题与减少动态效果。
- 复用代码保留组件编号、许可注释及 [MIT 许可](../lucian/LICENSE)。[中文源库](https://github.com/luo1989/lucian-uxui-zh) · [上游说明](https://github.com/Seokwoooo/lucian-uxui)

## 本地检索

用 [UI UX Pro Max](../ui-ux-pro-max/scripts/search.py) 查规范。以弹窗为例，焦点归还查 `ux`，动画参考查 Lucian，已有实现的键盘缺陷直接复现。

```powershell
$search = Join-Path $ui 'ui-ux-pro-max/scripts/search.py'
python -B -X utf8 $search "弹窗关闭后恢复焦点" --domain ux -n 1
python -B -X utf8 $search "keyboard focus" --stack wpf -n 1
```

先查一个领域，核对首条动作和平台。中文偏题时用简短英文改写一次。缺少框架细节才查 `--stack`。整体视觉方向用 `--design-system`。预览与导出见[指南](../ui-ux-pro-max/guide.md)，默认只读。

## 外部设计工具

先按交付目标选一条路径，读取当前会话对应技能。已确认设计直接沿用。

- **Product Design**　体验评审用 `product-design:audit`，按关键步骤截图判断。探索方向用 `product-design:ideate`。从图片或网址实现原型用 `product-design:image-to-code` 或 `product-design:url-to-code`。原型与正式实现分别验收。
- **Mobbin**　需要真实产品参考时读 Mobbin 的 `search`。用通用操作词，按流程、单屏或局部选择 `search_flows`、`search_screens` 或 `search_sections`。基于参考改版用 `redesign-screen`。说明参考解决的问题，适配本项目组件和数据。
- **Figma**　实现设计稿读 `figma:figma-design-to-code`，定位节点、变量、组件与截图。写入时用 `figma:figma-use` 并按目标搭配 `figma:figma-generate-design`、`figma:figma-generate-library` 或 `figma:figma-add-prototyping`。SwiftUI 转换另读 `figma:figma-swiftui`。
