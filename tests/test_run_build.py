"""从命令行验证构建、并行隔离和延期回收。"""
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/build-storage-engineer/scripts"
PYTHON = [sys.executable, "-B", "-X", "utf8"]
CLEANUP = SCRIPTS / "cleanup.py"
BUILD = """
import os, sys
from pathlib import Path
tmp = Path(os.environ["CODEX_BUILD_TMP"])
keep = Path(os.environ["CODEX_BUILD_KEEP"])
assert tmp.is_relative_to(Path.cwd()) and keep.is_relative_to(Path.cwd())
assert all(Path(os.environ[key]) == tmp for key in ("TEMP", "TMP", "TMPDIR"))
(tmp / "first").write_bytes(b"object")
(tmp / "nested").mkdir()
(tmp / "nested" / "second").write_bytes(b"symbols")
(keep / sys.argv[1]).write_bytes(b"package")
"""


def contents(job):
    return {p.relative_to(job): p.read_bytes() if p.is_file() else None
            for p in job.rglob("*")}


class BuildCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name).resolve()
        self.root = self.cwd / "构建 目录"

    def build(self, *flags, extra="", artifact="release"):
        return [SCRIPTS / "run_build.py", "--root", self.root, *flags,
                "--", *PYTHON, "-c", BUILD + extra, artifact]

    def cli(self, *args, code=0):
        result = subprocess.run([*PYTHON, *args], cwd=self.cwd, check=False, capture_output=True,
                                encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout + result.stderr

    def only_job(self):
        job, = (self.root / ".codex-tmp").iterdir()
        return job

    def test_failure_returns_command_status_and_keeps_delivery(self):
        self.cli(*self.build(extra="sys.exit(7)"), code=7)
        self.assertEqual(list((self.root / ".codex-tmp").iterdir()), [])
        self.assertEqual((self.root / "keep/release").read_bytes(), b"package")

    def test_defer_preview_then_apply(self):
        self.cli(*self.build("--defer"))
        job = self.only_job()
        before = contents(job)
        self.assertEqual(before[Path("tmp/nested/second")], b"symbols")
        self.assertIn(str(job / "tmp"), self.cli(CLEANUP, job))
        self.assertEqual(contents(job), before)
        self.cli(CLEANUP, job, "--apply")
        self.assertFalse(job.exists())
        self.assertEqual((self.root / "keep/release").read_bytes(), b"package")

    def test_refusal_preserves_entire_job(self):
        changes = {
            "missing": lambda j: (j / "pending.json").unlink(),
            "added": lambda j: (j / "tmp/new").write_bytes(b"new"),
            "log": lambda j: (j / "review.log").write_bytes(b"preview"),
            "edited": lambda j: (j / "tmp/nested/second").write_bytes(b"changed size"),
            "directory": lambda j: (j / "tmp/nested/new").mkdir(),
        }
        for name, change in changes.items():
            with self.subTest(name=name):
                self.root = self.cwd / name
                self.cli(*self.build("--defer"))
                job = self.only_job()
                change(job)
                before = contents(job)
                self.cli(CLEANUP, job, "--apply", code=1)
                self.assertEqual(contents(job), before)

    def test_other_build_finishes_while_first_can_still_write(self):
        first = self.build(artifact="first", extra="""
Path("ready").touch()
sys.stdin.readline()
assert (tmp / "first").read_bytes() == b"object"
(tmp / "last").touch()
""")
        with subprocess.Popen([*PYTHON, *first], cwd=self.cwd, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8") as active:
            try:
                ready = self.cwd / "ready"
                deadline = time.monotonic() + 10
                while not ready.exists() and active.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue(ready.exists())
                job = self.only_job()
                before = contents(job)
                self.cli(CLEANUP, job, "--apply", code=1)
                self.cli(*self.build())
                self.assertEqual(self.only_job(), job)
                self.assertEqual(contents(job), before)
            finally:
                output, _ = active.communicate("done\n", timeout=15)
        self.assertEqual(active.returncode, 0, output)
        self.assertFalse(job.exists())
        for name in ("first", "release"):
            self.assertEqual((self.root / "keep" / name).read_bytes(), b"package")

    def test_link_to_shared_cache_blocks_cleanup(self):
        self.cli(*self.build(extra="""
import subprocess
cache = Path.cwd() / "shared"
cache.mkdir()
(cache / "live").write_bytes(b"active")
link = tmp / "cache"
if os.name == "nt":
    subprocess.run(["cmd", "/d", "/c", "mklink", "/J", link, cache], check=True, capture_output=True)
else:
    link.symlink_to(cache, target_is_directory=True)
"""))
        job = self.only_job()
        self.assertFalse((job / "pending.json").exists())
        self.assertTrue((job / "tmp/first").exists())
        self.assertEqual((self.cwd / "shared/live").read_bytes(), b"active")

    def test_denied_deletion_can_be_previewed_and_resumed(self):
        self.cli("-c", """
import runpy, sys
from pathlib import Path
def deny(event, args):
    if event == "os.remove" and Path(args[0]).name == "second":
        raise PermissionError("in use")
sys.addaudithook(deny)
sys.argv.pop(0)
sys.path.insert(0, str(Path(sys.argv[0]).parent))
runpy.run_path(sys.argv[0], run_name="__main__")
""", *self.build())
        job = self.only_job()
        self.assertFalse((job / "tmp/first").exists())
        self.assertIn("普通文件 1 个", self.cli(CLEANUP, job))
        self.assertEqual((job / "tmp/nested/second").read_bytes(), b"symbols")
        self.cli(CLEANUP, job, "--apply")
        self.assertFalse(job.exists())

    def test_insufficient_space_does_not_launch_command(self):
        marker = self.cwd / "started"
        report = self.cli(SCRIPTS / "run_build.py", "--root", self.root, "--peak-gib", "1e12",
                          "--", *PYTHON, "-c", "from pathlib import Path; Path('started').touch()", code=2)
        self.assertIn("空间不足", report)
        self.assertFalse(marker.exists())
        self.assertFalse(self.root.exists())


if __name__ == "__main__":
    unittest.main()
