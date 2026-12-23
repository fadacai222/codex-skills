# Codex 中文开发技能包

从排查一个按钮为什么没反应，到交付可安装的软件，这五个技能分别负责开发、界面、测试验收、专家构建和 README 写作。可以整套安装，也可以只选需要的部分。

[下载 ZIP](https://github.com/fadacai222/codex-skills/archive/refs/heads/main.zip) · [安装](#安装) · [试一次](#试一次) · [中文交互检索](#中文交互检索) · [手动安装与更新](#手动安装与更新)

## 安装

首次安装时把这段话复制到 **Codex 对话框**，发送即可。这段指令会保留同名目录。已装旧版的用户可以[单独更新 UI/UX 工程师](#手动安装与更新)。

```text
$skill-installer 请从 GitHub 仓库 fadacai222/codex-skills 的 main 分支安装下面五个技能。
先检查本机已有的技能，跳过同名目录，只安装缺少的项。
skills/software-development-team
skills/ui-ux-engineer
skills/qa-engineer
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
| 复现缺陷、回归测试、验收候选版本 | [QA 测试与验收专家](skills/qa-engineer/SKILL.md) | `$qa-engineer 验收快捷回复。修改后重开，检查填入的正文、已有草稿和发送次数。` |
| 创建长期使用的专家或岗位 | [专家构建师](skills/expert-builder/SKILL.md) | `$expert-builder 在当前项目创建一个发布审核专家，试用时只读，不发布。` |
| 编写或审阅 GitHub 首页 | [项目说明文档](skills/crafting-effective-readmes/SKILL.md) | `$crafting-effective-readmes 对照项目入口，检查 README 的安装步骤能否让新用户跑通。` |

**建议开发团队配合 UI/UX 和 QA 使用。** UI/UX 核对操作与反馈，QA 核对业务结果和下一次使用。团队复用同一版本的实测，沿用项目里的 `todolist/`、TODO、Issue 和交接记录，缺少归档位置时再参考[项目目录约定](skills/software-development-team/references/project-layout.md)。

QA 可以单独调用。需要独立委派时，可将 [qa_engineer.toml](agents/qa_engineer.toml) 放入 `~/.codex/agents/`，与 `$qa-engineer` 共用同一套方法。已有 Playwright Test JSON 报告时，可用 [Python 3 汇总脚本](skills/qa-engineer/references/evidence.md#playwright-test-json)区分普通通过、预期内失败、跳过和重试结果。

## 中文交互检索

想看一个能点的上传示例，可以直接发给 Codex。

```text
$ui-ux-engineer 在 Lucian 里找“上传失败重试”，只取最合适的一条。
把它导出为本地 HTML 预览，告诉我怎么触发失败、只重试失败的文件。
```

首条是 **#075 上传进度面板**。打开预览，点“上传文件”，等视频文件失败后点“重试”，再折叠、展开面板查看结果。预览模拟上传，接入项目时进度和成功状态取自真实请求。

UI/UX 工程师沿用项目的组件和主题，只在需要时选用对应工具。

| 你需要什么 | 用哪个工具 |
| --- | --- |
| 新建管理后台，搭表格和表单 | [Ant Design](skills/ui-ux-engineer/ant-design/guide.md) 提供 32 个模板，先选一个最接近的 |
| 看一次具体操作怎么反馈 | [Lucian](skills/ui-ux-engineer/references/specialties.md#lucian-交互组件) 离线检索 480 个组件，选定编号再读源码 |
| 查错误恢复、键盘焦点、配色或字体依据 | [UI UX Pro Max](skills/ui-ux-engineer/references/specialties.md#本地检索) 按领域查规范 |
| 改善页面层级、布局和视觉细节 | [Impeccable](skills/ui-ux-engineer/impeccable/guide.md) 按目标选一项工作流 |

例如已有上传列表，只缺重试反馈，就参考 #075。需要判断错误后该提供哪些操作，再查错误恢复规范。搜索“聊天输入框”会优先返回 #452。搜“多选下拉”时，图库只提供多选和下拉的分项参考，实际实现沿用项目支持多选的控件。

<details>
<summary>用 Python 3 在仓库根目录离线检索和预览</summary>

```shell
python -B -X utf8 skills/ui-ux-engineer/lucian/lookup.py "上传失败重试" -n 1
python -B -X utf8 skills/ui-ux-engineer/lucian/lookup.py 75 --preview upload-075.html
```

省略 `-n 1` 可比较最多三条摘要。预览会新建文件，已有同名文件时请换个文件名。只看交互逻辑时，把 `--preview upload-075.html` 换成 `--part js`。

</details>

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

- 阅读规则、查看模板和写文档无需安装前端依赖。Lucian 检索和导出只用 Python 3 标准库。
- 本地设计检索和 npm 包版本核对使用 Python 3。README 图片检查另需 Git、Python 3.10+、`markdown-it-py` 和 `Pillow`。
- Impeccable 首次运行可能需要联网下载对应平台的引擎。Figma、Mobbin 等外部工具仅在相关任务中使用，需单独连接。
- 需要独立智能体时，实际分工取决于当前会话支持的角色和权限。

[Codex 技能与目录说明](https://developers.openai.com/codex/skills/) · [第三方来源与许可](THIRD_PARTY_NOTICES.md)
