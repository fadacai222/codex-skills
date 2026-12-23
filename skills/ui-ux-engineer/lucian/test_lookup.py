"""Run with python -B -X utf8 lucian/test_lookup.py."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import lookup


def cli(*args):
    out = StringIO()
    with patch.object(sys, "argv", ["lookup.py", *args]), redirect_stdout(out):
        lookup.main()
    return out.getvalue()


class LookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(Path(__file__).with_name("gallery.zip")) as archive:
            cls.catalog = json.loads(archive.read("index.json"))

    def test_first_choice_by_action(self):
        for query, expected in {
            "上传失败重试": "075", "文件上传失败后重试": "075", "上传 失败 重试": "075",
            "拖拽上传": "032", "聊天输入框": "452", "聊天输入框自动增高": "452",
            "chat input": "452", "滑动回复": "078", "侧边栏折叠": "417",
            "按钮加载": "438", "loading-button": "438", "搜索框展开": "027",
        }.items():
            with self.subTest(query=query):
                rows = lookup.search(self.catalog, query, limit=1)
                self.assertEqual([row["id"] for row in rows], [expected])

    def test_distinct_components_with_same_english_title(self):
        rows = lookup.search(self.catalog, "FAQ Accordion")
        self.assertEqual([row["id"] for row in rows], ["044", "424"])

    def test_no_unrelated_uploads(self):
        for query in ("下载失败重试", "上传未知动作", "天气预报"):
            self.assertEqual(lookup.search(self.catalog, query), [])

    def test_partial_references_are_labelled(self):
        self.assertEqual(lookup.search(self.catalog, "多选下拉"), [])
        for query in ("多选下拉", "多选 下拉", "下拉多选"):
            out = cli(query)
            self.assertIn("分项参考", out)
            self.assertIn("多选 · #019", out)
            self.assertIn("下拉 · #031", out)

    def test_compact_excerpt_keeps_the_requested_action(self):
        out = cli("上传失败重试", "-n", "1")
        self.assertEqual(len(out.splitlines()), 1)
        self.assertTrue(out.startswith("#075"))
        self.assertIn("重试", out)
        self.assertEqual(len(cli("上传 进度").splitlines()), 3)

    def test_links_and_source_parts(self):
        self.assertEqual(cli("75"), cli("https://uxui.skyagentai.xyz/#075"))
        with ZipFile(Path(__file__).with_name("gallery.zip")) as archive:
            item = json.loads(archive.read("075.json"))
        for part in ("html", "css", "js"):
            out = cli("#075", "--part", part)
            self.assertEqual(out, item["credit"] + "\n" + item[part].strip() + "\n")


if __name__ == "__main__":
    unittest.main()
