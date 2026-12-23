# 设计场景与工具

PowerShell 示例的 `$ui` 指当前 `ui-ux-engineer/SKILL.md` 所在目录。按需选一条命令。

## 资讯阅读

资讯和阅读工具默认方便扫读、核实来源和收藏。首屏展示多条内容，系统无衬线字体，标题、来源和时间对齐，详情按需展开。除非用户指定，避免杂志封面、巨幅题图、印刷衬线大标题或暖纸底配朱红版画的组合。

## Lucian 交互组件

[离线图库](../lucian/gallery.zip)含 480 个组件。[检索器](../lucian/lookup.py)仅用 Python 3 标准库。

```powershell
$lucian = Join-Path $ui 'lucian/lookup.py'
python -B -X utf8 $lucian "文件没传上去，能再试一次吗" -n 1
python -B -X utf8 $lucian 75 --part js
```

- 用中文描述对象、动作和结果，按触发、反馈与恢复路径选。首条偏题才改用短词或去掉 `-n 1` 比较三条。分项参考不能证明组合可用。多选下拉沿用项目多选控件。纯装饰优先删减。
- 方案用摘要。确定编号后直接取 `--part html`、`css`、`js` 或 `code`，也可传带 `#编号` 的链接。主题用 `tokens`，预览用 `--preview 新文件.html`。用户指定多项时按要求处理。
- 保留控件、事件和无障碍语义，`--ux-*` 映射到项目主题，样式限于组件。借用 #008 时，剪贴板写入成功才显示对勾，失败可重试。借用 #075 时，无进度数据只显示进行中，收到成功响应再完成。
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
