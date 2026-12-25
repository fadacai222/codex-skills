"""只读核对 Android 目标。无参数时仅列出 ADB 目标和状态。"""

import argparse
import re
import subprocess
import sys


def select_target(listing, serial):
    targets = []
    for line in listing.splitlines():
        fields = line.split(maxsplit=2)
        if len(fields) < 2 or line.startswith(("List of devices attached", "*")):
            continue
        if serial is None:
            print(line)
        if serial is None or fields[0] == serial:
            state = "no permissions" if "no permissions" in line else fields[1]
            targets.append((fields[0], state))
    if not targets:
        raise ValueError(f"未找到目标 {serial}" if serial else "未发现 ADB 目标")
    if len(targets) != 1:
        raise ValueError("存在多个目标，请用 --serial 指定唯一目标")
    name, state = targets[0]
    if state != "device":
        raise ValueError(f"{name} 不可用，状态为 {state}")
    return name


def check_package(shell, package, expected, expected_code):
    installed = shell("pm", "list", "packages", "--user", "current", package)
    if f"package:{package}" not in installed.splitlines():
        raise ValueError(f"当前 Android 用户未查到已安装的 {package}")
    # 更新过的系统应用还可能列出出厂版本，只取第一个对应包的记录。
    dump = shell("dumpsys", "package", package)
    record = dump.partition(f"Package [{package}]")[2].partition("Package [")[0]
    version = re.search(r"(?m)^[ \t]*versionName=(.*)$", record)
    actual = version[1].strip() if version else ""
    if not actual or actual == "null":
        raise ValueError(f"无法读取 {package} 的 versionName")
    code = re.search(r"(?m)^[ \t]*versionCode=(\d+)", record)
    print(f"{package}  versionName={actual}" + (f"  versionCode={code[1]}" if code else ""))
    if expected is not None and actual != expected:
        raise ValueError(f"{package} 版本不符，预期 {expected}，实际 {actual}")
    if expected_code is not None and (not code or int(code[1]) != expected_code):
        raise ValueError(f"{package} versionCode 未匹配预期构建 {expected_code}")


def inspect_target(args):
    def adb(*command):
        result = subprocess.run(
            [args.adb, *command], check=False, capture_output=True, encoding="utf-8", timeout=15
        )
        if result.returncode:
            raise ValueError(result.stderr.strip() or f"ADB 查询失败，退出码 {result.returncode}")
        return result.stdout.strip()

    serial = select_target(adb("devices", "-l"), args.serial)
    if args.serial is None and args.package is None:
        return

    def shell(*command):
        return adb("-s", serial, "shell", *command)

    model = shell("getprop", "ro.product.model")
    release = shell("getprop", "ro.build.version.release")
    if not model or not release:
        raise ValueError(f"无法读取 {serial} 的型号或 Android 版本")
    print(f"{serial}  {model}  Android {release}")
    emulator = (
        serial.startswith("emulator-")
        or model.startswith("sdk_gphone")
        or shell("getprop", "ro.kernel.qemu") == "1"
        or shell("getprop", "ro.boot.qemu") == "1"
    )
    print("发现模拟器线索" if emulator else "未发现模拟器线索，不能据此认定为真机")
    if args.package:
        check_package(shell, args.package, args.version, args.version_code)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb", help="ADB 可执行文件路径，默认从 PATH 查找")
    parser.add_argument("--serial", help="adb devices 列出的序列号")
    parser.add_argument("--package", help="当前 Android 用户安装的完整包名")
    parser.add_argument("--version", help="要求完全匹配的 versionName，需配合 --package")
    parser.add_argument("--version-code", type=int, help="要求匹配的 versionCode，需配合 --package")
    args = parser.parse_args(argv)
    if (args.version is not None or args.version_code is not None) and not args.package:
        parser.error("核对版本或构建号需要 --package")
    package_pattern = r"[A-Za-z]\w*(\.[A-Za-z]\w*)*"
    if args.package is not None and not re.fullmatch(package_pattern, args.package, re.ASCII):
        parser.error("--package 需要完整的 Android 包名")
    try:
        inspect_target(args)
    except OSError as error:
        print(f"无法运行 {args.adb}，请核对 --adb 或 PATH。{error}", file=sys.stderr)
        return 1
    except (ValueError, subprocess.TimeoutExpired) as error:
        print(f"目标未确认，{error}", file=sys.stderr)
        return 1
    print("仅核对目标信息，未执行业务验收。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
