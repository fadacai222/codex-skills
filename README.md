# Codex 中文开发与美术技能包

在 Codex 里用 `$software-development-team` 或 `$art-design-team` 描述你想完成的事。简单修改由当前负责人直接处理，复杂任务按需分工。需求和接口已经明确时，可以直接用 `$software-engineer` 实现功能、修复缺陷并验证结果。

[下载 ZIP](https://github.com/fadacai222/codex-skills/archive/refs/heads/main.zip) · [近期改动](#近期改动) · [安装](#安装) · [试一次](#试一次) · [选择技能](#选哪个技能) · [官网设计](#官网设计与交付) · [项目交接](#可选的本地项目交接) · [配置 Agent](#配置-agent) · [构建清理](#构建清理) · [自动化与真机验收](#自动化与真机验收) · [中文交互检索](#中文交互检索) · [手动安装与更新](#手动安装与更新)

## 近期改动

| 日期 | 改动 | 详情 |
| --- | --- | --- |
| 2026-12-26 | 软件团队和 DevOps 推送前会把本批变化写进 README，推送后提供对应分支的改动和提交链接。 | [推送流程](skills/software-development-team/references/readme.md#仓库首页同步) |
| 2026-12-26 | 官网首屏保留两版供你选择，选定后再完成整页并独立审稿。 | [804853c](https://github.com/fadacai222/codex-skills/commit/804853c421fcdd3efa456d4983252b29f6d147b8) |
| 2026-12-26 | 新增美术设计团队和 9 个可独立委派的岗位，开发团队也能直接协调美术工作。 | [241aec2](https://github.com/fadacai222/codex-skills/commit/241aec27e07d5066145f97dc0b3ac4c68a629903) |
| 2026-12-24 | 新增构建环境与磁盘管理工程师，按次隔离和清理构建临时文件，保留可复用的缓存。 | [14ff183](https://github.com/fadacai222/codex-skills/commit/14ff183ca178d53c6c540b3dd04553146937d9ea) |
| 2026-12-24 | QA 按改动选择自动化测试，真机验收前核对目标设备，交接时区分实测和模拟结果。 | [f406b43](https://github.com/fadacai222/codex-skills/commit/f406b43bed0f9a776849b72018d9d34f5132a312) |

[查看全部提交](https://github.com/fadacai222/codex-skills/commits/main/)

## 安装

仓库包含 **12 个技能和 17 份可选的 Agent 配置**（8 份开发/UI 岗位 + 9 份美术设计岗位）。可协调产品、架构、开发、美术设计、UI/UX、代码审查、QA、运维和构建环境管理。另有两个技能用于创建专家和编写 README。

首次安装时把下面这段话发给 Codex。它只安装技能。需要按岗位独立委派时，再[配置 Agent](#配置-agent)。如果已有旧版，请先看[更新步骤](#手动安装与更新)，同名目录会被跳过。

```text
$skill-installer 请从 GitHub 仓库 fadacai222/codex-skills 的 main 分支安装下面这些技能。
先检查本机已有的技能，跳过同名目录，只安装缺少的项。
skills/software-development-team
skills/art-design-team
skills/product-manager
skills/software-architect
skills/software-engineer
skills/ui-ux-engineer
skills/code-review-engineer
skills/qa-engineer
skills/devops-engineer
skills/build-storage-engineer
skills/expert-builder
skills/crafting-effective-readmes
安装后列出实际安装路径和跳过的项目。
```

安装后新开一个对话，输入 `$` 查找技能。若尚未出现，重启 Codex。没有 `$skill-installer` 时可以[手动安装](#手动安装与更新)。

## 试一次

无需准备项目。把这段模拟发布任务发给 Codex，看看哪些工作可以继续、哪一步需要暂停。

```text
$software-development-team 只做发布评审，不执行任何操作。
本版计划交付 T1 按账号记住设备，T2 云同步暂缓。候选包包含 T1 和 T2，
更新日志只写了 T1。推送 release 分支会自动上线，目前只允许推送代码。
请判断能否推送，说明需要调整的内容和下一步。
```

团队应指出候选包多带了 T2。可以继续核对变更和测试证据，推送会直接上线，因此应在触发前暂停。把示例中的流水线改成“推送只运行单元测试”，再看团队能否区分推送代码和正式发布。

只想评审一个界面时，可以直接指定专家。

```text
$ui-ux-engineer 只做评审。订单表里我选中了 3 条记录，筛选后只剩 1 条可见，
按钮却仍显示“删除 3 条”。请说明风险、界面怎么改，以及怎么验证。
```

好的评审会先区分“允许跨筛选保留选择”和“只对当前结果操作”。前者要让人看清隐藏的两条记录并能取消选择，后者要同步更新选中数量和实际提交的订单 ID。

## 选哪个技能

| 要做的事 | 技能 | 可以直接发给 Codex 的请求 |
| --- | --- | --- |
| 修复问题、开发功能、测试打包 | [大型软件开发团队](skills/software-development-team/SKILL.md) | `$software-development-team 修复设置重启后丢失的问题，用同一个场景复测。` |
| 品牌官网、视觉定向、文案、平面广告、动效与独立盲审 | [美术设计团队](skills/art-design-team/SKILL.md) | `$art-design-team 为这个产品设计两张构图不同的桌面首屏样稿，先确认方向再做整站。` |
| 梳理需求、确定本版范围 | [产品经理](skills/product-manager/SKILL.md) | `$product-manager 把上次使用的设备改成按账号记忆，梳理旧设置的归属和验收场景。` |
| 技术选型、跨端契约与兼容升级 | [软件架构师](skills/software-architect/SKILL.md) | `$software-architect 客户端和后台进程不能同时升级，怎样切换到按账号存储？` |
| 实现功能或修复共享逻辑 | [高级软件开发工程师](skills/software-engineer/SKILL.md) | `$software-engineer 修复切换账号后旧请求覆盖当前选择的问题，验证切回原账号时选择仍正确。` |
| 评审交互、实现页面、调整布局 | [UI/UX 工程师](skills/ui-ux-engineer/SKILL.md) | `$ui-ux-engineer 修复窄窗口里被挤掉的操作列，保留现有主题。` |
| 独立审查候选变更 | [代码审查工程师](skills/code-review-engineer/SKILL.md) | `$code-review-engineer 只读检查当前差异，切换账号后会不会连上另一个账号的设备？` |
| 复现缺陷、回归测试、验收候选版本 | [QA 测试与验收专家](skills/qa-engineer/SKILL.md) | `$qa-engineer 验收快捷回复。修改后重开，检查填入的正文、已有草稿和发送次数。` |
| 评估流水线、打包部署或恢复 | [构建发布与运维工程师](skills/devops-engineer/SKILL.md) | `$devops-engineer 只读检查推送这个分支会触发什么，说明是否会部署生产环境。` |
| 预估空间、隔离构建、处理清理被拒 | [构建环境与磁盘管理工程师（铲屎官）](skills/build-storage-engineer/SKILL.md) | `$build-storage-engineer 只读盘点当前项目构建目录，列出最大的 5 项，指出哪些还要核实。` |
| 创建长期使用的专家或岗位 | [专家构建师](skills/expert-builder/SKILL.md) | `$expert-builder 在当前项目创建一个发布审核专家，试用时只读，不发布。` |
| 编写或审阅 GitHub 首页 | [项目说明文档](skills/crafting-effective-readmes/SKILL.md) | `$crafting-effective-readmes 对照项目入口，检查 README 的安装步骤能否让新用户跑通。` |

团队沿用项目里的 `todolist/`、TODO、Issue 和交接记录。开发交回自测入口和证据，UI/UX 核对操作与反馈，QA 核对业务数据和下一次使用。同一版本、设备和操作下可以共享证据。要求独立验收时由未参与实现的人实测。

## 官网设计与交付

新官网或整站改版先交**两版能直接打开的桌面首屏，由你选**。两版用同一份文案，在主角、布局和阅读顺序里至少改变两项。选定后再做后续板块、内页、手机适配和完整动效。已确认方向或明确要求直接做完整站时跳过选稿。

成品另交[独立审稿](skills/art-design-team/references/blind-review.md)。静态页面检查两端画面和操作。动态页面另看无人操作的完整循环、暂停恢复短片和减少动态模式。截图和录像同轮分组。检查海报、价格等[图上文字](skills/art-design-team/library/ads/index.md#图上文字对比度)时，若成图无法分离文字和背景，用同尺寸无字底图复核。

软件打包时在产物目录维护[版本看板](skills/software-development-team/references/versioning.md#版本看板)，每个包记录更新内容、解决的问题、验证情况、已知问题和文件位置。

## 可选的本地项目交接

已有项目记录可以继续使用。想让两个团队共用本地资料时，把 [opc_auto.py](kit/opc_auto.py) 复制到 `~/OPC-KB/kit/`，在 `~/OPC-KB/公司库/` 准备三份 UTF-8 文件。

| 文件 | 初始内容 |
| --- | --- |
| `01-共享规范.md` | 允许复制到项目的共享规范，正文不能为空 |
| `04-本机项目.md` | 包含标题 `## 项目目录` |
| `05-最近交付.md` | 包含标题 `# 最近交付` |

启用后，负责人在实际项目里维护 `docs/opc/`，可在项目指令中追加入口。美术与开发共用原需求编号，如 `#42`。只读任务不写库。项目记录已保存、公司库索引未完成时，命令返回 3。修复索引后用相同参数重试，可补齐索引并保留原交接记录。公司库的项目索引包含本机路径，请留在本地。

## 配置 Agent

直接用 `$技能名` 即可在当前对话中工作。想让另一位工程师独立评审代码时，安装对应技能，再把 [agents](agents/) 中的角色文件复制到 `~/.codex/agents/`。Windows 默认目录为 `%USERPROFILE%\.codex\agents\`。自定义了 `CODEX_HOME` 时使用其下的 `agents/`。

| 岗位 | 技能调用名 | Agent 配置文件 |
| --- | --- | --- |
| 产品经理 | `$product-manager` | [product_manager.toml](agents/product_manager.toml) |
| 软件架构师 | `$software-architect` | [software_architect.toml](agents/software_architect.toml) |
| 高级软件开发工程师 | `$software-engineer` | [software_engineer.toml](agents/software_engineer.toml) |
| UI/UX 工程师 | `$ui-ux-engineer` | [ui_ux_engineer.toml](agents/ui_ux_engineer.toml) |
| 代码审查工程师 | `$code-review-engineer` | [code_review_engineer.toml](agents/code_review_engineer.toml) |
| QA 测试与验收专家 | `$qa-engineer` | [qa_engineer.toml](agents/qa_engineer.toml) |
| 构建发布与运维工程师 | `$devops-engineer` | [devops_engineer.toml](agents/devops_engineer.toml) |
| 构建环境与磁盘管理工程师 | `$build-storage-engineer` | [build_storage_engineer.toml](agents/build_storage_engineer.toml) |
| 美术总监 | `$art-design-team` | [art_director.toml](agents/art_director.toml) |
| 文案设计师 | `$art-design-team` | [copywriter.toml](agents/copywriter.toml) |
| 网页视觉设计师 | `$art-design-team` | [web_visual_designer.toml](agents/web_visual_designer.toml) |
| 视觉资产设计师 | `$art-design-team` | [visual_artist.toml](agents/visual_artist.toml) |
| 独立美术审稿师 | `$art-design-team` | [visual_critic.toml](agents/visual_critic.toml) |
| 品牌设计师 | `$art-design-team` | [brand_designer.toml](agents/brand_designer.toml) |
| 平面设计师 | `$art-design-team` | [graphic_designer.toml](agents/graphic_designer.toml) |
| 动效设计师 | `$art-design-team` | [motion_designer.toml](agents/motion_designer.toml) |
| 三维艺术家 | `$art-design-team` | [three_d_artist.toml](agents/three_d_artist.toml) |

新开对话，在有待审查改动的项目里试一次。

```text
请委派给 code_review_engineer，只读审查当前改动，重点看升级后旧设置能否继续使用。
请给出受影响的操作、代码位置和复验办法。
```

团队按[岗位分工](skills/software-development-team/references/multi-agent.md#岗位分工)交接结果。需要改进团队本身时，可以让 `$software-development-team` 根据一次实际任务[更新并试用相关规则](skills/software-development-team/references/project-management.md#技能迭代)。

## 构建清理

用团队做大型构建时，执行人可以在同一条命令里检查空间、建立独立临时目录并在结束后回收。常规收尾无需另开 Agent。

```text
$software-development-team 沿用项目命令打一个测试包。隔离本轮临时文件，
保留安装包和失败日志，别动并行任务。如果清理受限，告诉我保留位置和预览方法。
```

在仓库根目录试一次。这个示例用 Python 写入一个临时文件，正常结束后会显示“已回收本轮临时区，移除 1 个文件”。

```shell
python -B -X utf8 skills/build-storage-engineer/scripts/run_build.py --root ./DemoBuild -- python -c "import tempfile,pathlib; pathlib.Path(tempfile.gettempdir(),'demo.tmp').write_text('sample')"
```

将 `--` 后面的部分换成项目的前台构建命令，Windows 上例如 `npm.cmd run build`。把 `--root` 指向**项目专用、不会被清空或打包的工作目录**。如果项目会清空 `build`，就选它旁边的目录，避免误删并行任务和保留的证据。

预计新增 20 GiB 时，在 `--` 前加 `--peak-gib 20`，空间不足会在启动前提示。需要定位大文件时才运行 `python -B -X utf8 skills/build-storage-engineer/scripts/disk_usage.py ./DemoBuild --top 5`。

| 场景 | 结果 |
| --- | --- |
| 同一项目并行构建 | 每次单独设置子进程的 `TEMP`、`TMP`、`TMPDIR` 和 `CODEX_BUILD_TMP`。只回收本轮临时区。项目原有的 `target`、`dist` 和共享缓存照旧 |
| 要留包或报告 | 产物放在临时区外，或在 `CODEX_BUILD_KEEP` 下按任务分名保存。定向 Playwright 脚本在这里单独保留每次的报告、日志与附件 |
| 构建失败或还要分析现场 | 普通失败仍按原退出码返回并回收临时文件。想保留现场，在 `--` 前加 `--defer`。中断、仍有子进程或无法判断时保留目录 |
| 清理未获批准 | 不重复已执行的命令。若已有清单，用 `python -B -X utf8 skills/build-storage-engineer/scripts/cleanup.py "本次运行目录"` 预览。确认空闲且获授权后，原命令加 `--apply` 只回收这一轮 |

自动回收仅覆盖经脚本启动的同步前台任务。它不安装定时服务，也不清扫历史目录。守护进程、审批受限和历史占用见[隔离与延期](skills/build-storage-engineer/references/cleanup.md)。

## 自动化与真机验收

在项目里把要验证的结果交给 QA，已有报告或测试入口可以一并给出。

```text
$qa-engineer 验收快捷回复。把账号 A 的正文改为“明天见”，完全退出再启动，
确认插入的是新正文，B 的草稿没变，发送次数为零。只用测试账号。
先复用本版自测证据，再补跑关键用例。桌面安装版和 Android 真机分别交结论。
```

如果只有浏览器刷新测试通过，QA 会保留这条结果，单列还缺的进程重启和真机证据。连接了多台手机时先按设备号选定，核对包名、版本名和构建号后再操作。

| 已有条件 | 入口 |
| --- | --- |
| 有 Playwright 用例 | [定向执行](skills/qa-engineer/references/automation.md#定向运行-playwright)支持文件、行号和浏览器项目，每次保留独立报告和日志 |
| 已有 JSON 报告 | [只读汇总](skills/qa-engineer/references/evidence.md#playwright-test-json)默认展示最多 10 条需复核记录，优先显示错误和失败，保留各项目计数 |
| 需要实机确认 | [设备实测](skills/qa-engineer/references/devices.md)涵盖 Android 目标核对与设备测试、iOS 真机用例及桌面进程重启 |

在仓库根目录运行下列命令可查看 ADB 目标。它只读设备信息，不安装应用。未检测到设备时会提示“未发现 ADB 目标”并返回非零状态。

```shell
python -B -X utf8 skills/qa-engineer/scripts/android_target.py
```

## 中文交互检索

用日常说法描述想改善的操作，就能在本地找交互示例。试试把这段话发给 Codex。

```text
$ui-ux-engineer 在 Lucian 里查“文件没传上去，能再试一次吗”，只取最合适的一条。
把它导出为本地 HTML 预览，告诉我怎么触发失败、只重试失败的文件。
```

首条是 **#075 上传进度面板**。打开预览，点“上传文件”，等视频文件失败后点“重试”，再折叠、展开面板查看结果。预览模拟上传，接入项目时进度和成功状态取自真实请求。

| 你可以这样搜 | Lucian 首条参考 | 可以借用的细节 |
| --- | --- | --- |
| 复制成功提示、拷贝完成提示 | #008 复制转对勾按钮 | 对勾和“已复制”气泡 |
| 密码显示隐藏、点击小眼睛显示密码 | #036 密码强度计 | 眼睛图标切换明文与遮蔽 |
| 聊天输入框自动扩高、聊天框打字多了自动变高 | #452 AI 提示词输入框 | 输入时逐行增高 |
| 按钮加载状态、发布按钮点完转圈，成功打勾 | #438 发布进度按钮 | 加载、完成与恢复 |

遇到“下拉框里一次选好几个”，图库会分别给出多选和下拉的参考。实际开发仍要选用支持多选的控件。

### 四个设计工具怎么配合

已有实现能满足要求时直接复用。缺什么查什么，确认过的设计决定在后续步骤继续沿用。

| 你需要什么 | 用哪个工具 |
| --- | --- |
| 新建管理后台，搭表格和表单 | [Ant Design](skills/ui-ux-engineer/ant-design/guide.md) 提供 32 个模板，先选一个最接近的 |
| 看一次具体操作怎么反馈 | [Lucian](skills/ui-ux-engineer/references/specialties.md#lucian-交互组件) 离线检索 480 个组件，选定编号再读源码 |
| 查错误恢复、键盘焦点、配色或字体依据 | [UI UX Pro Max](skills/ui-ux-engineer/references/specialties.md#本地检索) 按领域查规范 |
| 改善页面层级、布局和视觉细节 | [Impeccable](skills/ui-ux-engineer/impeccable/guide.md) 按目标选一项工作流 |

例如，给现有的 Ant Design 复制按钮加反馈时，可以借用 #008 的对勾动效。**等剪贴板写入成功再显示对勾**，失败时提示重试。保留原按钮、品牌配色和键盘焦点。需要核对反馈规范时，用同一句“复制成功提示”查 UI UX Pro Max，就能找到 `Success Feedback`。

<details>
<summary>用 Python 3 在仓库根目录离线检索和预览</summary>

```shell
python -B -X utf8 skills/ui-ux-engineer/lucian/lookup.py "文件没传上去，能再试一次吗" -n 1
python -B -X utf8 skills/ui-ux-engineer/lucian/lookup.py 75 --preview upload-075.html
python -B -X utf8 skills/ui-ux-engineer/ui-ux-pro-max/scripts/search.py "复制成功提示" -n 1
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

要启用推送前更新 README 的流程，同步更新 `software-development-team`、`devops-engineer` 和 `crafting-effective-readmes`。只推送功能分支时，近期改动显示在该分支的 README，合并后才会出现在默认分支首页。

从 11 个技能的版本升级时，补装 `art-design-team` 并复制对应的 9 份美术 Agent TOML（按需），同步更新 `software-development-team`、`software-engineer`、`code-review-engineer`、`qa-engineer`、`devops-engineer`、`ui-ux-engineer`、`expert-builder` 及根目录 `ruff.toml`。

从 10 个技能的版本升级时，补装 `build-storage-engineer`，同步更新 `software-development-team`、`software-engineer`、`devops-engineer` 和 `qa-engineer`。需要独立委派磁盘盘点时再复制 `build_storage_engineer.toml`。

更新自动化和真机验收时，替换 `qa-engineer` 目录。使用开发团队时同步 `software-development-team`，已配置独立 QA 岗位的用户一并更新 `qa_engineer.toml`。

只更新中文交互检索和设计工具分工时，替换完整的 `ui-ux-engineer` 目录即可，其他技能和岗位配置可以保留。

从六位专家的版本升级时，更新 `software-development-team` 和 `devops-engineer`，补装 `software-engineer`。需要独立委派开发时再复制 `software_engineer.toml`。

从仅有开发团队、UI/UX 和 QA 的版本升级时，更新原有技能，在[安装清单](#安装)中选择缺少的专家。使用独立岗位的用户也要同步对应的 TOML 文件，保留自己修改过的设置。

## 什么时候需要额外工具

- 阅读规则、查看模板和写文档无需安装前端依赖。Lucian 检索和导出只用 Python 3 标准库。
- 构建隔离、空间盘点和临时文件回收使用 Python 3.9+ 标准库。
- 本地设计检索和 npm 包版本核对使用 Python 3。README 图片检查另需 Git、Python 3.10+、`markdown-it-py` 和 `Pillow`。
- QA 脚本使用 Python 3 标准库。定向执行另需项目已有的 Node.js、Playwright Test 和对应浏览器。无 `node_modules/@playwright/test` 时可用 Python 3.11+ 的 `pytest` 搭配 `playwright`/`httpx`。Android 核对需 ADB，iOS 真机自动化需已配对的 Mac 和 Xcode 或相应的设备 CI。
- 美术脚本使用 Python 3.11+。图片检查、转 WebP 和盲审打包用 `Pillow`。图上文字对比度检查另需 `NumPy`。录像用 `playwright` 和系统 Chrome。录像和视频盲审需 `ffmpeg`、`ffprobe`，放入 `PATH` 或 `~/.codex/skill-tools/oil-motion/bin`。
- [Taste 试排](skills/ui-ux-engineer/taste/guide.md)使用 Node.js 22+ 和本机浏览器。[GSAP 指南](skills/ui-ux-engineer/gsap/guide.md)随附参考资料和示例代码。[分层视差](skills/art-design-team/library/parallax/guide.md)仅在指定该效果且确认费用后启用。
- SVG 小尺寸验证需 `resvg` 与可选 `svgo`，印前转换按需装 `ImageMagick`。3D 检查与压缩可用 `@gltf-transform/cli`、`trimesh` 和 `pygltflib`，Blender 按需安装。
- 仓库根目录提供统一静态检查配置 [ruff.toml](ruff.toml)，对技能 Python 脚本运行 `ruff check` 门禁。`Noto Sans SC` / `Noto Serif SC` 两份超大可变字体（共约 41 MiB）未随仓库打包，按需按 [assets/index.md](skills/art-design-team/library/assets/index.md) 指引从上游下载。
- 通用检索与协作 CLI（按需）：`rg`、`fd`、`jq`、`yq`、`gh`、`mypy` 及目标项目语言工具链（`cargo`、`go`、`java`、`cmake`、`pwsh` 等）。
- Impeccable 首次运行可能需要联网下载对应平台的引擎。Figma、Mobbin 等外部工具仅在相关任务中使用，需单独连接。
- 需要独立智能体时，实际分工取决于当前会话支持的角色和权限。

在仓库根目录运行 `python -B -X utf8 -m unittest discover -s tests` 执行回归测试。完整测试环境需要 Python 3.11+、Git、`markdown-it-py`、`Pillow`、`NumPy`、`playwright`、Chrome 和 FFmpeg。平台专用场景在对应系统运行，字体实图用例还需要 ImageMagick 和对应字体。

[Codex 技能与目录说明](https://developers.openai.com/codex/skills/) · [第三方来源与许可](THIRD_PARTY_NOTICES.md)
