# 设备实测

先选本次需要验证的平台。用已授权的测试账号与隔离数据，记录系统、机型、实际运行的包或路径、版本、构建号与渠道。设备标识只留在本地，对外用代号。替换安装、清数据、解除配对或改系统权限须在授权内。

选一项可回读的变化，例如把账号 A 的快捷回复从甲改成乙。操作后按原要求重开、重连或切换账号，核对 A 实际填入乙、B 的内容不变、没有多发。用例启动和业务断言分别判断。断连后核对同一目标和上次写入结果，再决定是否重试。

## Android

在技能目录运行[只读核对脚本](../scripts/android_target.py)。先看目标列表，再替换示例中的设备号、包名和候选版本。已有明确目标直接用第二条。ADB 不在 PATH 时加 `--adb 路径`。

```shell
python -B -X utf8 scripts/android_target.py
python -B -X utf8 scripts/android_target.py --serial SERIAL --package com.example.app --version 1.2.3 --version-code 123
```

无设备、未授权、离线、多机未选或版本不符返回非零。核对当前 Android 用户和完整包名。同名版本以构建号和安装来源区分。模拟器标记只能提供线索，真机要求还要对照手头设备或设备平台记录。设备不可用时保留该项，其他平台继续。

优先沿用项目的 Android 测试入口。已安装匹配的测试包且允许执行时，用同一序列号查询 runner，核对目标包后运行具体方法。示例中的类、方法和 runner 换成项目实际值。

```shell
adb -s SERIAL shell pm list instrumentation
adb -s SERIAL shell am instrument -w -e class "com.example.ReplyTest#reopen" com.example.app.test/androidx.test.runner.AndroidJUnitRunner
```

核对实际执行的测试名、数量、失败与崩溃。零用例、测试进程中断或只看到 ADB 命令成功都不能通过。无测试包时用授权的真实界面操作，按同一预期取证。项目已有 Appium 或 Maestro 时固定同一设备和应用，保留原测试数据。

[ADB 目标选择](https://developer.android.com/tools/adb) · [设备测试命令](https://developer.android.com/studio/test/command-line)

## iOS

在已配置签名及配对的 Mac 或设备 CI 上，从项目 Scheme 确认可用目标。区分实体设备和模拟器，核对 Bundle ID、构建号及测试计划。以下命令会构建和部署测试版本，仅用于允许此操作的任务。在项目目录替换工作区、Scheme、设备 ID 和测试标识，结果路径使用新文件名。

```shell
xcodebuild -workspace App.xcworkspace -scheme App -showdestinations
xcodebuild test -workspace App.xcworkspace -scheme App -destination 'platform=iOS,id=DEVICE_ID' -only-testing:AppUITests/ReplyTests/testReopen -resultBundlePath Reply.xcresult
```

从结果包核对实际目标、用例、断言和附件。验收已分发的安装包时保留该安装，直接走授权的交互路径。开发构建通过不能代替分发包验收。推送、外设、权限和后台恢复在要求的真机上分别验证。没有真机时交付已有模拟器或静态结果，并标明缺失操作。

[Xcode 定向测试](https://developer.apple.com/library/archive/technotes/tn2339/_index.html) · [查看运行结果](https://developer.apple.com/documentation/xcode/running-tests-and-interpreting-results)

## 桌面端

验证安装版从安装入口启动，先排除旧实例接管。Windows 可用 `Get-Process -Id 进程号 | Select-Object Id,Path,StartTime` 核对实例，再查实际文件版本。macOS 核对运行的应用包、版本和构建号。自动化优先沿用项目已有的 UI Automation、XCUITest 或 Electron 测试，按控件名称和角色操作。

关窗、驻留托盘、退到后台和完全退出分开观察。重启测试应确认原进程退出，再复用同一隔离配置启动并实际使用保存值。多品牌分别验证配置目录、升级入口和系统权限。
