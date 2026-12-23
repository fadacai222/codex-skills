"""离线重放 ADB 查询输出。"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import subprocess
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/qa-engineer/scripts/android_target.py"
main = runpy.run_path(str(SCRIPT))["main"]
HEADER = "List of devices attached\n"
PHONE = "TEST42    device usb:1-2 product:husky model:Pixel_8_Pro device:husky transport_id:1\n"
AVD = "emulator-5554  device product:sdk_gphone64_x86_64 model:sdk_gphone64_x86_64 transport_id:2\n"
PACKAGE = ("--package", "com.example.app")
LIST = "pm list packages --user current com.example.app"
DUMP = "dumpsys package com.example.app"
RECORD = """Packages:
  Package [com.example.app] (5ab7):
    versionCode=123 minSdk=26 targetSdk=35
    versionName=1.2.3
Hidden system packages:
  Package [com.example.app] (a271):
    versionCode=100 minSdk=26 targetSdk=33
    versionName=1.0.0
"""


class AndroidTarget(unittest.TestCase):
    def setUp(self):
        self.queries = {
            "getprop ro.product.model": "Pixel 8 Pro",
            "getprop ro.build.version.release": "15",
            "getprop ro.kernel.qemu": "",
            "getprop ro.boot.qemu": "",
            LIST: "package:com.example.app.debug\npackage:com.example.app\n",
            DUMP: RECORD,
        }

    def cli(self, *args, devices=PHONE, target=None, adb="adb"):
        def run(command, **kwargs):
            if command == [adb, "devices", "-l"]:
                return subprocess.CompletedProcess(command, 0, HEADER + devices)
            self.assertIsNotNone(target, "目标未选定时不得运行 shell")
            self.assertEqual(command[:4], [adb, "-s", target, "shell"])
            output = self.queries[" ".join(command[4:])]
            if output is None:
                return subprocess.CompletedProcess(command, 1, "", "adb: device offline\n")
            return subprocess.CompletedProcess(command, 0, output)

        stdout, stderr = StringIO(), StringIO()
        with patch("subprocess.run", run), redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                code = main(args)
            except SystemExit as error:
                code = error.code
        return code, stdout.getvalue() + stderr.getvalue()

    def test_inventory_only(self):
        code, output = self.cli()
        self.assertEqual(code, 0)
        self.assertIn("TEST42", output)
        self.assertIn("未执行业务验收", output)

    def test_no_implicit_substitution(self):
        for devices, args, reason in (
            ("", (), "未发现"),
            ("TEST42 unauthorized usb:1-2\n", PACKAGE, "unauthorized"),
            ("TEST42 no permissions (missing udev rules)\n", PACKAGE, "no permissions"),
            (PHONE + AVD, (), "--serial"),
            (PHONE + AVD, PACKAGE, "--serial"),
            (PHONE, ("--serial", "MISSING"), "MISSING"),
            (PHONE + "OTHER offline\n", ("--serial", "OTHER"), "offline"),
        ):
            with self.subTest(devices=devices, args=args):
                code, output = self.cli(*args, devices=devices)
                self.assertNotEqual(code, 0)
                self.assertIn(reason, output)

    def test_disconnected_during_query(self):
        self.queries[DUMP] = None
        code, output = self.cli(*PACKAGE, target="TEST42")
        self.assertNotEqual(code, 0)
        self.assertIn("device offline", output)

    def test_exact_device_and_active_package(self):
        adb = "Android SDK/platform-tools/adb"
        code, output = self.cli(
            "--adb", adb, "--serial", "TEST42", *PACKAGE, "--version", "1.2.3",
            devices=AVD + PHONE, target="TEST42", adb=adb,
        )
        self.assertEqual(code, 0, output)
        for value in ("Pixel 8 Pro", "Android 15", "不能据此认定为真机", "versionCode=123",
                      "com.example.app", "versionName=1.2.3", "未执行业务验收"):
            self.assertIn(value, output)

    def test_emulator_serial_or_property(self):
        for devices, serial, qemu in ((AVD, "emulator-5554", ""), (PHONE, "TEST42", "1")):
            with self.subTest(serial=serial):
                self.queries["getprop ro.boot.qemu"] = qemu
                code, output = self.cli("--serial", serial, devices=devices, target=serial)
                self.assertEqual(code, 0)
                self.assertIn("\n发现模拟器线索", output)

    def test_wrong_version_or_missing_active_version(self):
        for record in (RECORD, RECORD.replace("versionName=1.2.3", "versionName=null")):
            with self.subTest(record=record):
                self.queries[DUMP] = record
                code, output = self.cli(*PACKAGE, "--version", "1.0.0", target="TEST42")
                self.assertNotEqual(code, 0)
                self.assertIn("versionName", output)

    def test_same_version_name_different_build(self):
        for expected, status in (("123", 0), ("124", 1)):
            code, output = self.cli(*PACKAGE, "--version", "1.2.3", "--version-code",
                                    expected, target="TEST42")
            self.assertEqual(code, status, output)
        self.queries[DUMP] = RECORD.replace("versionCode=123", "")
        code, output = self.cli(*PACKAGE, "--version-code", "100", target="TEST42")
        self.assertNotEqual(code, 0, output)

    def test_similar_package_is_not_a_match(self):
        self.queries[LIST] = "package:com.example.app.debug\n"
        del self.queries[DUMP]
        code, output = self.cli(*PACKAGE, target="TEST42")
        self.assertNotEqual(code, 0)
        self.assertIn("当前 Android 用户", output)

    def test_version_requires_package(self):
        code, output = self.cli("--version", "1.2.3")
        self.assertNotEqual(code, 0)
        self.assertIn("--package", output)


if __name__ == "__main__":
    unittest.main()
