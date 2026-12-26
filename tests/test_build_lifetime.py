"""每次用独立 CLI 检测进程，避免把测试进程加入作业。"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/build-storage-engineer/scripts/lifetime.py"
CLI = """
import json, os, runpy, sys
from pathlib import Path
run_command = runpy.run_path(sys.argv[1])["run_command"]
result = run_command(sys.argv[2:], dict(os.environ, RUN_DIR=os.getcwd()))
Path("result.json").write_text(json.dumps(result), encoding="ascii")
"""


class BuildLifetime(unittest.TestCase):
    def launch(self, program, *args, setup=""):
        with tempfile.TemporaryDirectory() as root:
            cli = subprocess.run(
                [sys.executable, "-B", "-c", setup + CLI, str(SCRIPT),
                 sys.executable, "-B", "-c", program, *args],
                cwd=root, check=False, input="stdin", text=True, capture_output=True, timeout=15,
            )
            self.assertEqual(cli.returncode, 0, cli.stderr)
            result = json.loads((Path(root) / "result.json").read_text(encoding="ascii"))
            return result, cli.stdout, cli.stderr

    def test_sync_inherits_directory_arguments_and_streams(self):
        result, out, err = self.launch("""
import os, sys
assert os.getcwd() == os.environ["RUN_DIR"]
print(sys.argv[1], sys.stdin.read())
print("stderr", file=sys.stderr)
""", "one & two")
        self.assertEqual(result, [0, True], err)
        self.assertEqual(out, "one & two stdin\n")
        self.assertEqual(err, "stderr\n")

    def test_exit_code_and_interrupt(self):
        self.assertEqual(self.launch("raise SystemExit(23)")[0], [23, True])
        self.assertEqual(self.launch("raise SystemExit(130)")[0], [130, False])

    @unittest.skipIf(os.name == "nt", "仅 POSIX 会话需转发信号")
    def test_interrupt_reaches_foreground_job(self):
        for sig in (2, 15):
            with self.subTest(signal=sig):
                result, out, err = self.launch("""
import os, signal, sys, time
def stop(signum, frame):
    print("stopped")
    sys.exit(0)
sig = int(sys.argv[1])
signal.signal(sig, stop)
os.kill(os.getppid(), sig)
time.sleep(2)
""", str(sig))
                self.assertEqual(result, [128 + sig, False], err)
                self.assertEqual(out, "stopped\n")

    def test_tracking_denied_still_runs_command(self):
        result, _, err = self.launch("raise SystemExit(12)", setup="""
import os
from unittest.mock import Mock
if os.name == "nt":
    import ctypes
    ctypes.WinDLL = Mock()
    ctypes.WinDLL.return_value.CreateJobObjectW.return_value = None
else:
    os.killpg = Mock(side_effect=PermissionError)
""")
        self.assertEqual(result, [12, False], err)

    def test_background_process_can_finish_after_check(self):
        result, out, err = self.launch("""
import subprocess, sys
subprocess.Popen([sys.executable, "-B", "-c", sys.argv[1]])
""", """
from pathlib import Path
import time
for _ in range(500):
    if Path("result.json").exists():
        print("still running")
        break
    time.sleep(0.01)
""")
        self.assertEqual(result, [0, False], err)
        self.assertEqual(out, "still running\n", err)


if __name__ == "__main__":
    unittest.main()
