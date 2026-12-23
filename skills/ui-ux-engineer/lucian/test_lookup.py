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

    def test_colloquial_queries_keep_the_action_and_object(self):
        for query, expected in {
            "复制完弹个已复制的提示": {"008"},
            "复制命令后图标变成勾": {"008", "272"},
            "拷贝完成提示": {"008"},
            "点击小眼睛显示密码": {"036", "062", "403"},
            "登录时想看清输入的密码": {"062", "403"},
            "聊天框打字多了自动变高": {"452"},
            "评论框自动撑高，顺便显示字数": {"028"},
            "发布按钮点完转圈，成功打勾": {"438"},
            "文件没传上去，能再试一次吗": {"075", "032"},
            "验证码填错了抖一下再清空": {"026", "406"},
            "复制后能不能给个反馈": {"008"},
            "把文件拖进去上传": {"032", "432"},
            "验证码能整串粘贴吗": {"026", "406"},
            "侧栏能收起来吗": {"040", "417"},
            "聊天输入框会不会自己变高": {"452"},
        }.items():
            with self.subTest(query=query):
                best, = lookup.search(self.catalog, query, limit=1)
                self.assertIn(best["id"], expected)

    def test_excerpt_explains_the_match(self):
        for query, prefix, action in (
            ("复制成功提示", "#008", "已复制"),
            ("密码显示隐藏", "#036", "露出密码"),
            ("聊天输入框自动扩高", "#452", "逐行长高"),
            ("按钮加载状态", "#438", "旋转圆环"),
        ):
            with self.subTest(query=query):
                line, = cli(query, "-n", "1").splitlines()
                self.assertTrue(line.startswith(prefix))
                self.assertIn(action, line)

    def test_specific_intent_beats_generic_feedback(self):
        for query, expected in {
            "按钮加载失败重试": "090",
            "按钮 loading 状态": "438",
            "查看密码强度": "036",
            "密码错误时显示提示": "062",
            "底部弹窗": "336",
            "手机验证码": "026",
        }.items():
            with self.subTest(query=query):
                self.assertEqual(lookup.search(self.catalog, query)[0]["id"], expected)

    def test_no_unrelated_matches(self):
        for query in ("下载失败重试", "下载失败后重新下载", "上传未知动作", "天气预报",
                      "复制失败提示", "复制失败后重试", "复制不成功怎么办"):
            self.assertEqual(lookup.search(self.catalog, query), [])
        for query in ("复制失败", "复制不成功", "复制失败提示"):
            self.assertNotIn("#", cli(query, "-n", "1"))

    def test_partial_references_are_labelled(self):
        self.assertEqual(lookup.search(self.catalog, "多选下拉"), [])
        for query in ("多选下拉", "多选 下拉", "下拉多选", "下拉框里一次选好几个"):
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
