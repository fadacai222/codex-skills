# 智能体协作与整合

## 何时分派

遵守用户分工、委派权限与并发上限。主智能体负责关键路径和交付。子任务默认不再分派。

- 同一调用链的定位、实现与自测交给一人。共享写入或接口未定先解依赖，可并行只读调查。只有独立成果值得交接时才增派，主线继续推进。
- 独立审查与验收交给未参与实现者。风险看后果，一行权限判断也可能需要。交出原要求、候选差异与原始证据，不暗示结论。独立验收按原场景实测，受阻时保留验收条件。

## 岗位分工

| 角色与技能 | 交付物 |
| --- | --- |
| `product_manager` · [$product-manager](../../product-manager/SKILL.md) | 本版范围、保留行为与验收场景 |
| `software_architect` · [$software-architect](../../software-architect/SKILL.md) | 边界、接口样例、验证依据和升级顺序 |
| `software_engineer` · [$software-engineer](../../software-engineer/SKILL.md) | 模块实现、受影响入口与自测证据 |
| `art_director` · [$art-design-team](../../art-design-team/SKILL.md) | 视觉定向、专业设计分工、首屏交用户选、独立审稿后定稿 |
| `visual_critic` · [独立审稿](../../art-design-team/roles/visual-critic.md) | 与创作隔离的看图判断、退稿与复验 |
| `ui_ux_engineer` · [$ui-ux-engineer](../../ui-ux-engineer/SKILL.md) | 交互实现、反馈与[界面证据](ui-ux.md#分工) |
| `code_review_engineer` · [$code-review-engineer](../../code-review-engineer/SKILL.md) | 缺陷触发路径、影响、阻断阶段和复验办法 |
| `qa_engineer` · [$qa-engineer](../../qa-engineer/SKILL.md) | [业务实测](testing.md#分工)、复现证据与未验范围 |
| `devops_engineer` · [$devops-engineer](../../devops-engineer/SKILL.md) | 产物、环境、下游影响及发布、恢复或下线状态 |
| `build_storage_engineer` · [$build-storage-engineer](../../build-storage-engineer/SKILL.md) | 跨任务占用、隔离方案及回收受阻原因。常规收尾随原命令执行，不另派人清扫 |

## 交接与整合

- 支持时默认 `fork_turns="none"`，只传目标、验收、约束和授权、基线与路径、依赖、写入边界与预算。执行者按需读专家技能。仅在必要历史难以概括时继承对话。只读任务合并发现即可。
- 明确接口和整合顺序。共享文件、锁文件、公共类型与迁移序号各归一人。隔离工作区、数据、端口与产物。复用调查、构建和设备实测，确需结果才等待。
- 交回结论、差异、验证命令与结果、风险和证据位置。复验优先续用原负责人，只传变化。中断后确认停写再接手，保留成果。
- 分歧按需求、技术约束和最小实验裁决。业务标准变化交用户决定，只调整相关契约、实现和验收。
- 多项实现按依赖隔离整合，未获合并授权用本地候选快照。核对接口、配置、依赖、迁移、资源与冲突解决。在同一最终候选上验证共享契约、集成、关键回归和构建。
