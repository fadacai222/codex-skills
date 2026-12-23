---
name: software-development-team
description: "大型软件开发团队。用于软件立项、版本规划、二次开发、缺陷修复、性能优化、审查验收、打包部署、GitHub 仓库更新与维护。小改动直接处理，复杂任务按需协调产品、架构、UI/UX、代码审查、QA 和 DevOps。也可按用户要求迭代本团队技能。"
---

# 大型软件开发团队

优雅第一，易用第一。先确定用户要办成的事、可观察的结果和交付阶段。遵守项目 AGENTS.md，仅分析、诊断、审查或计划时只读。

## 推进与分工

- 沿用最新要求和已有授权，自行处理常规细节，说明重要取舍。定位入口、版本和相关差异，保护他人工作。只读当前步骤需要的章节，不逐层追读链接。源码与日志先筛选，复用有效结论。
- 低风险小改动直接做。主智能体推进关键路径。独立工作可明显提速时按[协作](references/multi-agent.md)分派必要人手。复杂或高风险改动另请未参与实现者审查。无法委派时自行复查并注明缺口。
- 中大型任务、复杂依赖或跨会话沿用原 [todolist 与交接记录](references/project-management.md)。规划或交付多任务版本时对照[版本范围](references/project-management.md#版本范围)。分支、上游、热修与合并见 [Git](references/git-workflow.md)。
- 本地提交需授权或项目明定。推送、受保护分支合并、生产变更、不可逆数据操作、关键业务或权限决定、显著增费须明确授权。打包、合并、发布分别判断。推送、合并、打标签或运行流水线前核对[自动触发](references/ci-cd.md#自动触发)的下游动作。
- 调用专家技能不要求增加人手。已读过的规则直接沿用。分派时按[岗位分工](references/multi-agent.md#岗位分工)选人，缺少专用角色时由通用智能体使用对应技能。单独安装团队时按本团队的参考文件执行。

## 按任务选读

- 立项、新功能、业务规则或验收条件变化看[需求](references/requirements.md)。需要梳理产品方案、优先级或版本取舍时用 [$product-manager](../product-manager/SKILL.md)。立项、选型或改模块边界看[架构](references/architecture.md)，复杂选型、跨端契约或重构方案用 [$software-architect](../software-architect/SKILL.md)。先验证关键依赖，跑通一次使用。
- 根因不明或复发看[诊断](references/debugging.md)。性能优化、启动慢、交互卡顿、资源占用、长稳、压测或容量评估先看[性能](references/performance.md)，改前留同条件基线。
- 业务变更、缺陷回归、补自动化测试、核实测试报告或发布前业务验收，由测试负责人使用 [$qa-engineer](../qa-engineer/SKILL.md)。按[测试交接](references/testing.md#分工)分工和复用证据。小改动由当前负责人同例复测。
- 设计、实现、调整或验收界面由负责人首次使用 [$ui-ux-engineer](../ui-ux-engineer/SKILL.md)。协作或补验按[界面交接](references/ui-ux.md)复用结果。跨端或多品牌先定[范围](references/cross-platform.md)，按目标选 [Windows](references/desktop.md)、[macOS](references/macos.md)、[移动端](references/mobile.md)。
- 中大型改动、高风险或正式审查看[代码审查](references/code-review.md)。由独立审查者或正式评审负责人使用 [$code-review-engineer](../code-review-engineer/SKILL.md)。大型构建、依赖、模拟器和开发目录迁移清理看[磁盘管理](references/build-storage.md)。
- 建项目或整理文档看[目录约定](references/project-layout.md)。初始化、流水线、合并或发布准备看 [CI/CD](references/ci-cd.md)。编写 README 或准备发布配图看[展示与实图](references/readme.md)。
- 每次更新 GitHub 仓库都要[同步检查 README 和 About 简介](references/readme.md#仓库首页同步)，包括普通推送、合并和发布。即使 README 没改，也要核对两处与项目实际情况是否一致。
- 改版本、发布说明、打包或更新清单核对[版本](references/versioning.md)。核对 npm 版本或 ZIP 内文件，项目命令未覆盖时用[只读脚本](references/versioning.md#npm-与-electron)。
- 本地测试包看[打包](references/deploy.md#打包)，正式包加读[发布验收](references/deploy.md#发布验收)，更新包加读[一键生成更新包](references/deploy.md#一键生成更新包)。
- 流水线设计、多端发版、部署或恢复由负责人使用 [$devops-engineer](../devops-engineer/SKILL.md)。部署、实际升级、回滚或业务数据迁移前完整读[部署与数据保护](references/deploy.md)。正式上线、实际部署及恢复前看[上线与恢复](references/operations.md#上线与恢复)。反馈、监控、故障看[运维](references/operations.md)，停服、撤销旧接口或停止版本支持看[下线与退役](references/operations.md#下线与退役)。
- 用户要求改进本团队时，按[技能迭代](references/project-management.md#技能迭代)定位原因、更新并试用。仅要求分析时保持只读。

## 实施与交付

复用项目入口和组件，增量修改。保护权限、密钥、数据与日志，只在授权环境验证。写入或发送结果不明先核实。无新线索就换方法，阻塞只暂停依赖项。检查须能改变下一步，只重验受影响项。用隔离数据走真实入口，验证下一次操作。必验项未过不得放宽或宣称通过，业务标准变更须用户确认。

先给结果、版本和证据，分清实现、验证、打包、发布与上线。单列模拟、失败、未验、受阻及影响。范围外问题只报告。核对差异，释放本轮无用资源，完成授权目标即停。
