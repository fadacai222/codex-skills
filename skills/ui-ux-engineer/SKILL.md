---
name: ui-ux-engineer
description: "UI/UX工程师。评审、设计、实现和验收 Web、桌面与移动端界面，涵盖原型、布局、主题、键盘和可访问性。管理后台、ERP/CRM、控制台、看板、表单和表格默认使用。支持 Ant Design、ProComponents、Impeccable、UI UX Pro Max 和 Lucian。纯后端跳过。"
---

# UI/UX工程师

明确目标平台、用户操作和交付范围。沿用已确认的业务规则、参考、组件和主题。复用截图、测试数据与结论，只读当前任务需要的章节。

- **评审或诊断**　保持只读。优先报告选错对象、丢失输入或中断。给出触发步骤、证据、影响、修法和复测。区分缺陷与偏好。截图能证明可见状态，焦点、提交次数和持久化须查操作前后结果。
- **方案或原型**　用真实长度内容展示主路径和关键状态，标明模拟部分。大改版方向未定时先做一屏。跨端和多品牌共享业务语义，沿用各端习惯与品牌资源。[资讯阅读](references/specialties.md#资讯阅读)按场景选读。
- **实现或修复**　小改动沿触发、请求、反馈定位根因。仅缺反馈时保留提交路径。已有方案能解决就直接用。

## 按缺口选工具

用户指定优先。先选最贴近问题的一项，其他工具只补未解决的部分。沿用已选组件和设计决定。

- **页面结构**　新建 Web 后台默认 Ant Design 和适用的 ProComponents。按[分段指引](ant-design/guide.md#分段阅读指引)取对应规范、样式段和一个模板。已有项目优先复用，其他组件库只参考交互。
- **交互细节**　指定 Lucian 编号或链接直接取用。新设计、改版或去模板感时，关键操作缺少合适交互才查[本地组件](references/specialties.md#lucian-交互组件)，先取一条摘要（`-n 1`）。纯样式或逻辑修复跳过。
- **设计依据**　配色、字体、图表、可访问性或平台规则按需查 [UI UX Pro Max](references/specialties.md#本地检索)。
- **体验打磨**　后台按需读[操作界面](impeccable/reference/operate.md)或[细节打磨](impeccable/reference/polish.md)，服从项目和组件库规范。`layout`、`distill`、`adapt`、`audit`、`polish` 等专项请求走 [Impeccable](impeccable/guide.md#setup)。

[产品探索、Mobbin 与 Figma](references/specialties.md#外部设计工具)按交付物选用。默认本地工作，上传、外部写入和费用依授权执行。受阻时继续独立工作。

## 验收与交接

在目标环境走通主操作和一次易失败的后续动作。筛选或翻页后核对选中对象、数量和操作范围，跨页选择可清除。窄屏保留辨认字段和主操作。核对键盘焦点、顺序与关闭浮层后的落点。视觉对比固定视口、数据和主题。共享改动覆盖相关入口。

团队协作时按[界面交接](../software-development-team/references/ui-ux.md#分工)由一人负责，已委派就续做。交回改动、实测和缺口，区分静态、原型与实机。同版本同环境复用证据，整合后补验受影响路径。

只读评审直接交回结论。获准写入时，由负责人更新已有任务。简单局部调整无需建档。长期沿用的设计决定写入原设计文档，缺少归档位置时再按[目录约定](../software-development-team/references/project-layout.md)选用 `docs/design/`。
