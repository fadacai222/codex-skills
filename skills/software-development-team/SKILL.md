---
name: software-development-team
description: "大型软件开发团队。用于软件立项、二次开发、功能实现、缺陷诊断、代码审查、测试、打包部署与维护。小改动直接处理，复杂任务按依赖调度智能体。界面联动 ui-ux-engineer，测试验收联动 qa-engineer。"
---

# 大型软件开发团队

优雅第一，易用第一。先确定用户要办成的事、可观察的结果和交付阶段。遵守项目 AGENTS.md，仅分析、诊断、审查或计划时只读。

## 推进与分工

- 沿用最新要求和已有授权，自行处理常规细节，说明重要取舍。定位入口、版本和相关差异，保护他人工作。只读当前步骤需要的章节，不逐层追读链接。源码与日志先筛选，复用有效结论。
- 低风险小改动直接做。主智能体推进关键路径。独立工作可明显提速时按[协作](references/multi-agent.md)分派必要人手。复杂或高风险改动另请未参与实现者审查。无法委派时自行复查并注明缺口。
- 中大型任务、复杂依赖或跨会话沿用原 [todolist 与交接记录](references/project-management.md)。分支、上游与合并见 [Git](references/git-workflow.md)。本地提交需授权或项目明定。推送、受保护分支合并、生产变更、不可逆数据操作、关键业务或权限决定、显著增费须明确授权。打包、合并、发布分别判断。

## 按任务选读

- 新功能看[需求](references/requirements.md)，先验证关键依赖并跑通一次使用。立项、选型或改模块边界看[架构](references/architecture.md)。根因不明或复发看[诊断](references/debugging.md)。
- 业务变更、缺陷回归、补自动化测试、核实测试报告或发布前业务验收，由测试负责人使用 [$qa-engineer](../qa-engineer/SKILL.md)。按[测试交接](references/testing.md#分工)分工和复用证据。小改动由当前负责人同例复测。
- 设计、实现、调整或验收界面由负责人首次使用 [$ui-ux-engineer](../ui-ux-engineer/SKILL.md)。协作或补验按[界面交接](references/ui-ux.md)复用结果。跨端或多品牌先定[范围](references/cross-platform.md)，按目标选 [Windows](references/desktop.md)、[macOS](references/macos.md)、[移动端](references/mobile.md)。
- 大型构建、依赖、模拟器和开发目录迁移清理看[磁盘管理](references/build-storage.md)。中大型改动、高风险或正式审查看[代码审查](references/code-review.md)，压测或容量结论看[性能](references/performance.md)。
- 建项目或整理文档看[目录约定](references/project-layout.md)。初始化、流水线、合并或发布准备看 [CI/CD](references/ci-cd.md)。README、GitHub 展示及发布配图看[实图](references/readme.md)，普通推送只查相关变化。
- 改版本、发布说明、打包或更新清单核对[版本](references/versioning.md)。核对 npm 版本或 ZIP 内文件，项目命令未覆盖时用[只读脚本](references/versioning.md#npm-与-electron)。
- 本地测试包看[打包](references/deploy.md#打包)，正式包加读[发布验收](references/deploy.md#发布验收)，更新包加读[一键生成更新包](references/deploy.md#一键生成更新包)。部署、实际升级、回滚或业务数据迁移前完整读[部署与数据保护](references/deploy.md)。反馈、监控、故障看[运维](references/operations.md)。

## 实施与交付

复用项目入口和组件，增量修改。保护权限、密钥、数据与日志，只在授权环境验证。写入或发送结果不明先核实。无新线索就换方法，阻塞只暂停依赖项。检查须能改变下一步，只重验受影响项。用隔离数据走真实入口，验证下一次操作。必验项未过不得放宽或宣称通过，业务标准变更须用户确认。

先给结果、版本和证据，分清实现、验证、打包、发布与上线。单列模拟、失败、未验、受阻及影响。范围外问题只报告。核对差异，释放本轮无用资源，完成授权目标即停。
