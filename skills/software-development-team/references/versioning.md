# 版本一致性与发布检查

## 确定版本来源

沿用已有规则。缺省用 SemVer，稳定版不兼容改动升主版本，兼容新功能升次版本，兼容修复升补丁版本。初始版本和预发布按项目策略。独立发布的组件分别定版本并记录兼容关系。

每个组件选一个权威字段，供构建、关于页面和更新清单共用。明确标签前缀、Windows 文件版本第四段、构建号与产品版本的映射，日期包序号不能代替产品版本。

## 在本地和 CI 复用同一检查入口

- 构建前核对格式、锁文件中的应用版本、当前版本说明与 README 当前版本。保留示例、历史记录、依赖版本和兼容范围，禁止全局替换。
- 构建后从实际产物读取版本，核对适用的安装包元数据、程序显示、更新清单与标签。区分尚未生成和不适用。正式发布关联[已验产物](deploy.md#发布验收)。
- 必需项缺失、读取失败或不符时，输出来源、位置、期望和实际值，非零退出阻断发布。修复后复测，产物变化须重建并验收。改检查器时覆盖一致版本、说明过期、字段缺失和历史旧版本。

## npm 与 Electron

以源 `package.json` 为准时，在项目目录运行[只读脚本](../scripts/check_package.py)。用 Python 3 标准库，按需组合参数。Windows 示例按默认安装目录给出，其他位置用当前技能下的脚本路径。

```powershell
$check = Join-Path $HOME '.codex\skills\software-development-team\scripts\check_package.py'
python -X utf8 $check package.json --lock package-lock.json --zip dist/app.zip app/package.json --require app/main.js
```

`--lock` 比对顶层版本，若有 `packages` 则同时检查 `packages[""].version`。已解包用 `--unpacked dist/resources/app/package.json`。`--require` 可重复，按 ZIP 完整路径查文件条目。可选检查不适用时省略对应参数，传入空值会报错。脚本精确比对非空版本字符串。格式、ASAR、安装和运行由项目验收。
