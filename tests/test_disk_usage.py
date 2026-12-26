"""只在临时项目中验证容量判断、盘点范围和硬链接计数。"""

import importlib.util
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import mock_open, patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/build-storage-engineer/scripts/disk_usage.py"
spec = importlib.util.spec_from_file_location("disk_usage", SCRIPT)
disk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disk)


class DiskUsage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "项目"
        self.root.mkdir()

    def cli(self, *args, path=None, total=500, free=300):
        volume = (total * disk.GIB, (total - free) * disk.GIB, free * disk.GIB)
        output = StringIO()
        with patch("shutil.disk_usage", return_value=volume), redirect_stdout(output), redirect_stderr(output):
            code = disk.main([str(self.root if path is None else path), *args])
        return code, output.getvalue()

    def test_capacity_only_and_peak(self):
        with patch.object(Path, "iterdir", side_effect=AssertionError("不应遍历目录")):
            code, report = self.cli("--peak-gib", "12.5", free=13)
            self.assertEqual(code, 0)
            self.assertEqual(len(report.splitlines()), 1)
            self.assertIn("预计剩余 0.50 GiB", report)
            self.assertIn("先腾空间", report)
            self.assertEqual(self.cli("--peak-gib", "13", free=13)[0], 0)
            code, report = self.cli("--peak-gib", "13.1", free=13)
            self.assertNotEqual(code, 0)
            self.assertIn("空间不足", report)

    def test_remaining_space_advice(self):
        for total, levels in ((500, (200, 100, 50, 49)), (80, (16, 8, 4, 3))):
            for free, advice in zip(levels, ("余量充足", "留意", "减少并行", "先腾空间"), strict=True):
                with self.subTest(total=total, free=free):
                    code, report = self.cli("--peak-gib", "1", total=total, free=free + 1)
                    self.assertEqual(code, 0, report)
                    self.assertIn(advice, report)

    def test_invalid_requests(self):
        for peak in ("-1", "nan", "inf"):
            self.assertNotEqual(self.cli("--peak-gib", peak)[0], 0)
        self.assertNotEqual(self.cli("--top", "0")[0], 0)
        self.assertNotEqual(self.cli(path="")[0], 0)
        self.assertNotEqual(self.cli(path=self.root / "missing")[0], 0)
        with patch("os.path.ismount", return_value=True), patch.object(Path, "iterdir") as scan:
            code, report = self.cli("--top", "1")
            self.assertNotEqual(code, 0)
            self.assertIn("整盘", report)
            scan.assert_not_called()

    def test_top_with_hardlinks(self):
        first = self.root / "a-cache"
        second = self.root / "b-build"
        (first / "nested").mkdir(parents=True)
        second.mkdir()
        source = first / "nested" / "input"
        source.write_bytes(b"A" * 80)
        os.link(source, first / "copy")
        os.link(source, second / "copy")
        (second / "unique").write_bytes(b"B" * 90)
        (self.root / "small").write_bytes(b"C")
        code, report = self.cli("--top", "2")
        self.assertEqual(code, 0, report)
        self.assertLess(report.index("90 B  b-build"), report.index("80 B  a-cache"))
        self.assertNotIn("small", report)
        self.assertIn("重复硬链接 2", report)
        self.assertIn("非可释放空间", report)
        self.assertEqual((second / "copy").read_bytes(), b"A" * 80)

    def test_directory_link_never_traversed(self):
        target = self.root.parent / "outside"
        target.mkdir()
        (target / "private").write_bytes(b"DATA")
        link = self.root / "shortcut"
        if os.name == "nt":
            subprocess.run(["cmd", "/d", "/c", "mklink", "/J", link, target],
                           check=True, capture_output=True)
        else:
            link.symlink_to(target, target_is_directory=True)
        code, report = self.cli("--top", "1")
        self.assertEqual(code, 0, report)
        self.assertIn("不可读项 1", report)
        self.assertNotIn("shortcut", report)
        self.assertNotEqual(self.cli("--top", "1", path=link)[0], 0)

    def test_bind_mount_is_skipped_even_on_same_device(self):
        mounted = self.root / "mounted path"
        mounted.mkdir()
        (mounted / "outside").write_bytes(b"DATA")
        escaped = os.fsencode(mounted).replace(b"\\", b"\\134").replace(b" ", b"\\040")
        fixture = b"20 1 8:1 /dir " + escaped + b" rw - ext4 /dev/example rw\n"
        with patch("sys.platform", "linux"), patch("builtins.open", mock_open(read_data=fixture)):
            code, report = self.cli("--top", "1")
            self.assertEqual(code, 0, report)
            self.assertIn("不可读项 1", report)
            self.assertNotIn("mounted path", report)


if __name__ == "__main__":
    unittest.main()
