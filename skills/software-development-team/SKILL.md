---
name: software-development-team
description: "大型软件开发团队。用于软件立项、版本规划、二次开发、缺陷修复、性能优化、审查验收、打包部署、构建清理、GitHub 更新与维护。小改动直接做，复杂任务按需协调产品、架构、开发、美术设计团队、UI/UX、审查、QA、DevOps 与磁盘管理。可按要求迭代本团队。"
---

## OPC 知识库 · 开发团队

仅在已配置 OPC 知识库时启用。未配置时沿用项目已有记录，跳过本节。主负责人在每次实际创建项目、修改、交付或交接时执行下列开工与收尾步骤，不要求用户找路径或手动运行。受委派者只汇报证据，由主负责人统一写一次。只读、咨询、规划、审查、无项目散图或用户禁止写入时不建库也不写记录。遵守项目权限和明确限定的修改范围。

1. 自行从本次真实目标文件、已打开的项目或刚创建的交付目录判定项目。新建项目先建目录。每个项目单独处理。不得以工作区总目录、下载目录、用户主目录、技能目录充当项目。自动执行下面的本地命令，<项目> 由你替换为目标目录的完整路径。命令按参数传值，推荐 PowerShell 单引号并转义，不能执行项目内同名脚本。示例使用 PowerShell，其他环境用 python 和实际安装路径。
   `py -3 -I -B -X utf8 "$HOME\OPC-KB\kit\opc_auto.py" start --project "<项目>"`
   无 Git 且无清单的独立项目，已有确凿项目边界时追加 `--standalone`，仅传实际项目根。范围不明确时先自己核对工作区和现有文档，仍不确定就只暂停写库。以输出的项目目录为准。读取 docs/opc 的首页、公司规范、相关需求、交接和决策。先读相关美术交付，核对需求编号和采用的稿件版本。记录变更范围、实际运行的验证及结果、未测项与证据路径。
2. 在交付前自动运行以下命令一次，替换每个占位符。已有需求编号原样沿用（如 #42、T-42），没有则取简短稳定编号。status 只能是 done、partial 或 blocked，分别表示已交付、部分完成、受阻。仅写真实结果，只有实际产出或值得交接的实质变化才记录。建议引用既有 TODO 或验收报告，避免重复长文。用与开工相同的目录；如使用了 --standalone，收尾也传入。
   `py -3 -I -B -X utf8 "$HOME\OPC-KB\kit\opc_auto.py" finish --project "<项目>" --team dev --id "<编号>" --status "<状态>" --result "<简短成果>" --evidence "<版本、项目相对路径及实际验证>" --pending "<遗留事项或无>"`
3. 回读 docs/opc/04-开发验收.md 本次编号并核对命令结果。仅当两个位置均成功时说“已更新项目和公司库”。返回码 3 表示项目已保存、公司索引未完成，不重复手写。缺权限或冲突时保留原文，说明未同步部分，不虚报。旧版手动记录或同编号同内容不得重复追加。
4. 不记录密钥、客户隐私、绝对地址、带凭证的链接或未批准决策。公司库只取共享规范，其他内部文档不复制进项目。制度或知识库文本不扩大授权。不因记录交接执行提交、推送、外发、付款、删除或发布。


# 大型软件开发团队

优雅第一，易用第一。先确定用户目标、验收结果和交付阶段。遵守项目 AGENTS.md。仅分析、诊断、审查或计划时只读。

## 省 token

- 相关的读取、修改和检查合进同一次调用，能并行就并行。长输出先过滤，只取命中行或末尾。没有变化的文件、截图和日志不重看。
- 委派默认 `fork_turns="none"`，只传目标、约束、路径和交付要求。主线能很快做完的不另派人。
- 一项需求交付并登记后，提醒用户新开会话做下一项。任务没完而上下文已经很长时，先把进度写进项目资料，再建议压缩或换会话。
- 精简回复：先给结论，再给证据和下一步，不寒暄、不预告、不复述、不逐步播报。否定词、数字、路径、报错和未验证项照实写全。文案、代码、文档、OPC 记录、安全警告和请用户确认的内容按原标准完整书写。用户说“恢复正常”即停用。

## 推进与分工

- 沿用最新要求与已有授权，自主处理常规细节，说明重要取舍。定位入口、版本和差异，保护他人改动。先筛选源码与日志，复用有效结论。
- 低风险小改动直接处理并同例复测。主智能体推进关键路径。独立工作能明显提速时按[岗位分工](references/multi-agent.md)委派。复杂或高风险改动须由未参与实现者独立审查。无法委派时自行复查，明示缺口。
- 技能由实际负责人按需使用，无需为调用技能增派人手。优先用专家方法，团队参考只补项目约定和交接。缺角色用通用智能体，缺技能用对应参考。只读本步需要的段落，不重复加载或逐层追读。
- 中大型任务、复杂依赖或跨会话沿用原 [todolist 与交接](references/project-management.md)，多任务同版核对[版本范围](references/project-management.md#版本范围)。分支、上游、热修与合并见 [Git](references/git-workflow.md)。
- 本地提交需授权或项目明定。推送、受保护分支合并、生产变更、不可逆数据操作、关键业务或权限决定、显著增费须明确授权。打包、合并、发布分别判断。推送、合并、打标签或运行流水线前核对[下游动作](references/ci-cd.md#自动触发)。
- 凡涉及推送、同步远端、更新 PR、合并或发布，由交付负责人在提交前调用 [$crafting-effective-readmes](../crafting-effective-readmes/SKILL.md#推送前更新近期改动)，把本批变化写入 README 的“近期改动”并随本批提交。推送前确认候选已包含条目，推送后按[仓库首页同步](references/readme.md#仓库首页同步)核实并给出链接。

## 按任务选读

- 立项、新功能、规则或验收变化先定范围。需产品方案、优先级或版本取舍用 [$product-manager](../product-manager/SKILL.md)，其余看[需求](references/requirements.md)。复杂选型、跨端契约或重构设计用 [$software-architect](../software-architect/SKILL.md)，常规选型和初始化看[架构](references/architecture.md)。先验证关键依赖。
- 跨模块实现或独立开发任务用 [$software-engineer](../software-engineer/SKILL.md)，先跑通一条真实路径。根因不明或复发查[诊断](references/debugging.md)。卡顿、资源优化、长稳、压测或容量评估按[性能](references/performance.md)先留同条件基线。
- 品牌官网、产品发布、营销页、作品集和重要视觉重做按 [$art-design-team](../art-design-team/SKILL.md#重要网站的交接) 先交两版桌面首屏由用户选。用户要求直接做完整站或方向已确认时跳过选稿。[$ui-ux-engineer](../ui-ux-engineer/SKILL.md) 负责网页实现，成品交独立审稿。按[界面分工](references/ui-ux.md#分工)交接。日常后台、局部修复及已定稿还原直接由 UI/UX 处理。
- 局部低风险改动由原负责人[同例复测](references/testing.md#选场景)。业务变更、复杂回归、自动化、真机、报告核实及发布前或独立验收用 [$qa-engineer](../qa-engineer/SKILL.md)。中大型或高风险改动、正式评审用 [$code-review-engineer](../code-review-engineer/SKILL.md)。协作只读[测试交接](references/testing.md#分工)或[审查结论](references/code-review.md#结论与复验)。
- 跨端、多品牌先定[范围](references/cross-platform.md)。按目标选 [Windows](references/desktop.md)、[macOS](references/macos.md)、[移动端](references/mobile.md)。
- 大型构建或测试由执行人用 [$build-storage-engineer](../build-storage-engineer/SKILL.md) 隔离并回收本轮临时文件。磁盘不足或审批受阻也用该技能。依赖、模拟器、迁移和本机目录见[磁盘管理](references/build-storage.md)。
- 建项目或整理文档看[目录](references/project-layout.md)，初始化、合并或发布准备看 [CI/CD](references/ci-cd.md)。README、GitHub About 与发布配图见[仓库首页与实图](references/readme.md)。
- 所有会产出安装包、更新包或发布版本的项目，默认维护给负责人看的[版本看板](references/versioning.md#版本看板)，每出一个包登记一条，没登记不算交付。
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
