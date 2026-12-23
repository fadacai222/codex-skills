# Codex 中文开发技能包

从排查一个按钮为什么没反应，到交付可安装的软件，这四个技能分别负责开发、界面、专家构建和 README 写作。可以整套安装，也可以只选需要的部分。

[下载 ZIP](https://github.com/fadacai222/codex-skills/archive/refs/heads/main.zip) · [安装](#安装) · [试一次](#试一次) · [手动安装与更新](#手动安装与更新)

## 安装

把这段话复制到 **Codex 对话框**，发送即可。已有同名技能会保留。

```text
$skill-installer 请从 GitHub 仓库 fadacai222/codex-skills 的 main 分支安装下面四个技能。
先检查本机已有的技能，跳过同名目录，只安装缺少的项。
skills/software-development-team
skills/ui-ux-engineer
skills/expert-builder
skills/crafting-effective-readmes
安装后列出实际安装路径和跳过的项目。
```

安装后新开一个对话，输入 `$` 查找技能。若尚未出现，重启 Codex。没有 `$skill-installer` 时可以[手动安装](#手动安装与更新)。

## 试一次

不需要准备项目。把这句话发给 Codex，试试它能不能发现操作范围不清的问题。

```text
$ui-ux-engineer 只做评审。订单表里我选中了 3 条记录，筛选后只剩 1 条可见，
按钮却仍显示“删除 3 条”。请说明风险、界面怎么改，以及怎么验证。
```

好的评审会先区分“允许跨筛选保留选择”和“只对当前结果操作”。前者要让人看清隐藏的两条记录并能取消选择，后者要同步更新选中数量和实际提交的订单 ID。

## 选哪个技能

| 要做的事 | 技能 | 可以直接发给 Codex 的请求 |
| --- | --- | --- |
| 修复问题、开发功能、测试打包 | [大型软件开发团队](skills/software-development-team/SKILL.md) | `$software-development-team 修复设置重启后丢失的问题，用同一个场景复测。` |
| 评审交互、实现页面、调整布局 | [UI/UX 工程师](skills/ui-ux-engineer/SKILL.md) | `$ui-ux-engineer 修复窄窗口里被挤掉的操作列，保留现有主题。` |
| 创建长期使用的专家或岗位 | [专家构建师](skills/expert-builder/SKILL.md) | `$expert-builder 在当前项目创建一个发布审核专家，试用时只读，不发布。` |
| 编写或审阅 GitHub 首页 | [项目说明文档](skills/crafting-effective-readmes/SKILL.md) | `$crafting-effective-readmes 对照项目入口，检查 README 的安装步骤能否让新用户跑通。` |

**开发团队和 UI/UX 工程师建议成对安装。** 两者互相引用，开发任务遇到界面问题时会复用已有设计和测试结果。团队沿用项目里的 `todolist/`、TODO、Issue 和交接记录，缺少归档位置时再参考[项目目录约定](skills/software-development-team/references/project-layout.md)。专家构建师和 README 技能可各自安装。

## 手动安装与更新

1. [下载并解压 ZIP](https://github.com/fadacai222/codex-skills/archive/refs/heads/main.zip)，打开其中的 `skills` 目录。
2. 将需要的技能文件夹放到下表中的**一个**位置。保留文件夹名称和完整内容，避免多套一层 `skills`。
3. 确认能直接找到类似 `~/.agents/skills/ui-ux-engineer/SKILL.md` 的文件，再新开对话。

| 使用范围 | 放置目录 |
| --- | --- |
| Windows 当前用户 | `%USERPROFILE%\.agents\skills\` |
| macOS / Linux 当前用户 | `~/.agents/skills/` |
| 仅当前项目 | 项目根目录下的 `.agents/skills/` |

更新时先找到原安装目录。若用过安装器，也检查 `$CODEX_HOME/skills` 或 `~/.codex/skills`。把旧版移到技能目录之外备份，保留自己的修改，再把新版放回原路径。要恢复时换回备份即可。卸载只需移走对应技能文件夹。

## 什么时候需要额外工具

- 阅读规则、使用示例和写文档无需安装前端依赖。UI 工程师内置 32 个 Ant Design 页面和组件模板，已有项目优先沿用自己的组件库。
- 本地设计检索和 npm 包版本核对使用 Python 3。README 图片检查另需 Git、Python 3.10+、`markdown-it-py` 和 `Pillow`。
- Impeccable 首次运行可能需要联网下载对应平台的引擎。Figma、Mobbin 等外部工具仅在相关任务中使用，需单独连接。
- 需要独立智能体时，实际分工取决于当前会话支持的角色和权限。

[Codex 技能与目录说明](https://developers.openai.com/codex/skills/) · [第三方来源与许可](THIRD_PARTY_NOTICES.md)
