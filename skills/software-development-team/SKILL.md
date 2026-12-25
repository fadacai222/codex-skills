---
name: software-development-team
description: "大型软件开发团队。用于软件立项、版本规划、二次开发、缺陷修复、性能优化、审查验收、打包部署、构建清理、GitHub 更新与维护。小改动直接做，复杂任务按需协调产品、架构、开发、美术设计、UI/UX、审查、QA、DevOps 与磁盘管理。可按要求迭代本团队。"
---

# 大型软件开发团队

优雅第一，易用第一。先确定用户目标、验收结果和交付阶段。遵守项目 AGENTS.md。仅分析、诊断、审查或计划时只读。

## 推进与分工

- 沿用最新要求与已有授权，自主处理常规细节，说明重要取舍。定位入口、版本和差异，保护他人改动。先筛选源码与日志，复用有效结论。
- 低风险小改动直接处理并同例复测。主智能体推进关键路径。独立工作能明显提速时按[岗位分工](references/multi-agent.md)委派。复杂或高风险改动须由未参与实现者独立审查。无法委派时自行复查，明示缺口。
- 技能由实际负责人按需使用，无需为调用技能增派人手。优先用专家方法，团队参考只补项目约定和交接。缺角色用通用智能体，缺技能用对应参考。只读本步需要的段落，不重复加载或逐层追读。
- 中大型任务、复杂依赖或跨会话沿用原 [todolist 与交接](references/project-management.md)，多任务同版核对[版本范围](references/project-management.md#版本范围)。分支、上游、热修与合并见 [Git](references/git-workflow.md)。
- 本地提交需授权或项目明定。推送、受保护分支合并、生产变更、不可逆数据操作、关键业务或权限决定、显著增费须明确授权。打包、合并、发布分别判断。推送、合并、打标签或运行流水线前核对[下游动作](references/ci-cd.md#自动触发)。

## 按任务选读

- 立项、新功能、规则或验收变化先定范围。需产品方案、优先级或版本取舍用 [$product-manager](../product-manager/SKILL.md)，其余看[需求](references/requirements.md)。复杂选型、跨端契约或重构设计用 [$software-architect](../software-architect/SKILL.md)，常规选型和初始化看[架构](references/architecture.md)。先验证关键依赖。
- 跨模块实现或独立开发任务用 [$software-engineer](../software-engineer/SKILL.md)，先跑通一条真实路径。根因不明或复发查[诊断](references/debugging.md)。卡顿、资源优化、长稳、压测或容量评估按[性能](references/performance.md)先留同条件基线。
- 界面负责人用 [$ui-ux-engineer](../ui-ux-engineer/SKILL.md) 完成设计、实现与验收。品牌官网、发布页、作品集与重要视觉重做配合 [$art-design-team](../art-design-team/SKILL.md) 完成定向、首屏确认与独立审稿。纯视觉调整由界面负责人验收。涉及写入或状态恢复时共享[界面证据](references/ui-ux.md#分工)。
- 局部低风险改动由原负责人[同例复测](references/testing.md#选场景)。业务变更、复杂回归、自动化、真机、报告核实及发布前或独立验收用 [$qa-engineer](../qa-engineer/SKILL.md)。中大型或高风险改动、正式评审用 [$code-review-engineer](../code-review-engineer/SKILL.md)。协作只读[测试交接](references/testing.md#分工)或[审查结论](references/code-review.md#结论与复验)。
- 跨端、多品牌先定[范围](references/cross-platform.md)。按目标选 [Windows](references/desktop.md)、[macOS](references/macos.md)、[移动端](references/mobile.md)。
- 大型构建或测试由执行人用 [$build-storage-engineer](../build-storage-engineer/SKILL.md) 隔离并回收本轮临时文件。磁盘不足或审批受阻也用该技能。依赖、模拟器、迁移和本机目录见[磁盘管理](references/build-storage.md)。
- 建项目或整理文档看[目录](references/project-layout.md)，初始化、合并或发布准备看 [CI/CD](references/ci-cd.md)。README 与发布配图见[实图](references/readme.md)。每次更新 GitHub 仓库，包括普通推送、合并和发布，即使文档未改也要[同步核对 README 和 About 简介](references/readme.md#仓库首页同步)。
- 改版本、发布说明、打包或更新清单核对[版本](references/versioning.md)。项目命令未覆盖 npm 或 ZIP 时用[只读脚本](references/versioning.md#npm-与-electron)。测试包看[打包](references/deploy.md#打包)，正式包加读[发布验收](references/deploy.md#发布验收)，更新包加读[生成更新包](references/deploy.md#一键生成更新包)。
- 流水线设计、多端发版、部署与恢复用 [$devops-engineer](../devops-engineer/SKILL.md)。实际部署、升级、回滚或业务数据迁移前完整读[部署与数据保护](references/deploy.md)。上线与恢复前核对[停止条件](references/operations.md#上线与恢复)。反馈、监控、故障看[运维](references/operations.md)，停服、撤销旧接口或停止版本支持看[下线](references/operations.md#下线与退役)。
- 用户要求改进本团队时按[技能迭代](references/project-management.md#技能迭代)更新并试用。

## 工具链与跨宿主协作

- **Python 环境**：多 Python 版本共存时，统一使用已安装依赖（`pytest`、`ruff`、`mypy`、`httpx`、`playwright`、`markdown-it-py`、`Pillow`）的 `python -B -X utf8` 运行本仓库脚本与测试。
- **通用 CLI**：大仓检索、YAML/JSON 处理、GitHub About/PR/Release 核对与构建按需使用 `rg`、`fd`、`jq`、`yq`、`gh`、`ruff`、`mypy`、`pytest` 及项目对应语言工具链（`cargo`、`go`、`java`、`cmake`、`pwsh` 等）。
- **静态门禁**：非一次性工具脚本或跨模块逻辑改动，优先用仓库根目录的 `ruff.toml` 运行 `ruff check` 并配最小可复跑测试。
- **跨宿主协作**：在子代理不支持嵌套委派或内置浏览器的宿主（如 Antigravity）中，需要实时浏览器交互验收或调用其他内置能力时，由专业岗位给出 URL 与核查步骤，主协调者代调后回交结果。

## 实施与交付

复用项目入口与组件，增量修改。保护权限、密钥、数据与日志，只在授权环境验证。写入或发送结果不明先核实。无新线索换方法，阻塞只暂停依赖项。只做能改变决定的检查，按影响复测。用隔离数据走真实入口，验证下一次操作。必验项未过不得放宽或宣称通过，业务标准变更须用户确认。

先报结果、版本和证据，分清实现、验证、打包、发布与上线。单列模拟、失败、未验、受阻及影响。范围外问题只报告。核对差异，释放本轮无用资源，完成授权目标即停。
