# 项目目录

保留项目原有布局、命名和工具约定。`todolist/`、TODO、REQUIREMENTS、Issue 和里程碑继续按[任务与交接](project-management.md)维护。路线图、决策、安全、进度和交接记录沿用原位置。

新项目或缺少归档位置时按内容选用下列路径。有内容才建文件，从已有入口链接。AGENTS.md 只留简洁执行规则。

| 内容 | 默认位置 |
| --- | --- |
| 开发协作规则、项目使用说明、版本更新 | `AGENTS.md`、`README.md`、`CHANGELOG.md` |
| 给负责人看的[版本看板](versioning.md#版本看板) | `release/版本看板.md` |
| 产品需求、技术架构、产品设计 | `docs/requirements/`、`docs/architecture/`、`docs/design/` |
| 接口契约、测试方案、部署与发布 | `docs/api/`、`docs/testing/`、`docs/deployment/` |
| 源码、工程脚本 | `src/`、`scripts/` |
| 单元、集成、端到端用例 | `tests/unit/`、`tests/integration/`、`tests/e2e/` |
| GitHub 流水线、任务模板、PR 模板 | `.github/workflows/`、`.github/ISSUE_TEMPLATE/`、`.github/PULL_REQUEST_TEMPLATE.md` |

例如已有 `todolist/T-123.md` 跟踪表单改版，在原任务记录进展和验收结果。长期沿用的交互决定写入现有设计稿或 DESIGN.md，缺少入口才用 `docs/design/`，任务链接到对应章节。需求拆分时保留原 REQUIREMENTS 入口。创建目录不代表获准启用工作流或发布。
