"""Run with python -B -X utf8 -m unittest discover -s tests."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_LZMA, ZipFile

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/software-development-team/scripts"
MEMBER = "app/package.json"
PACKAGE = ("check_package.py", "package.json", "--zip", "app.zip", MEMBER)
README = ("check_readme.py", "--no-ui")


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, script, *args):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", SCRIPTS / script, *args],
            cwd=self.root, check=False, capture_output=True, encoding="utf-8",
        )

    def assert_blank_rejected(self, command, *options):
        for option in options:
            for value in ("", "   "):
                with self.subTest(option=option, value=value):
                    result = self.cli(*command, option, value)
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    # argparse 的用法提示包含所有参数，只检查具体报错。
                    self.assertIn(option, result.stderr.strip().split("\n")[-1])

    def assert_no_fallback(self, command, option, value):
        with self.subTest(option=option, value=value):
            result = self.cli(*command, option, value)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertNotIn("Traceback", result.stderr)

    def make_package(self, compression=ZIP_DEFLATED):
        manifest = b'{"version":"1.2.3"}'
        (self.root / "package.json").write_bytes(manifest)
        with ZipFile(self.root / "app.zip", "w", compression) as archive:
            archive.writestr(MEMBER, manifest)

    def test_package_options_with_zip(self):
        self.make_package()
        (self.root / "package-lock.json").write_bytes(
            b'{"version":"1.2.3","packages":{"":{"version":"1.2.3"}}}'
        )
        (self.root / "unpacked.json").write_bytes(b'{"version":"1.2.3"}')
        for args in ((), ("--lock", "package-lock.json", "--unpacked", "unpacked.json")):
            with self.subTest(args=args):
                result = self.cli(*PACKAGE, *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(MEMBER, result.stdout)
        self.assert_blank_rejected(PACKAGE, "--lock", "--unpacked")
        (self.root / "old.json").write_bytes(b'{"version":"1.2.2"}')
        for option in ("--lock", "--unpacked"):
            self.assert_no_fallback(PACKAGE, option, "old.json")

    def test_corrupt_zip_reports_manifest(self):
        path = self.root / "app.zip"
        # 夹具无扩展字段，文件名后即压缩数据。分别破坏 DEFLATE 块类型和 LZMA 属性。
        for method, offset, value in ((ZIP_DEFLATED, 0, 0b111), (ZIP_LZMA, 4, 0xff)):
            with self.subTest(compression=method):
                self.make_package(method)
                data = bytearray(path.read_bytes())
                data[data.index(MEMBER.encode()) + len(MEMBER) + offset] = value
                path.write_bytes(data)
                result = self.cli(*PACKAGE)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn(MEMBER, result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_readme_options_with_valid_head(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, env=env, check=True)

        git("init", "-q")
        for name in ("README.md", "README.en.md"):
            (self.root / name).write_text("# Demo\n", encoding="utf-8")
        git("add", "README.md", "README.en.md")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "docs")
        for args, entry in (
            ((), "README.md"),
            (("--ref", "HEAD", "--readme", "README.en.md"), "README.en.md"),
        ):
            with self.subTest(args=args):
                result = self.cli(*README, *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(entry, result.stdout)
        self.assert_blank_rejected(README, "--repo", "--ref", "--readme")
        self.assert_no_fallback(README, "--ref", "missing-ref")
        self.assert_no_fallback(README, "--readme", "missing.md")


if __name__ == "__main__":
    unittest.main()
