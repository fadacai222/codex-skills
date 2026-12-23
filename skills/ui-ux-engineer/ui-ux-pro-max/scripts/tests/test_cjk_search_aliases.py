#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regression tests for Chinese interaction and Chinese/Japanese product aliases.

Verifies that common Chinese and Japanese queries resolve accurately
even without whitespace word boundaries around CJK terms, while preserving
ASCII token boundaries and abstaining on unrelated CJK queries.

Run with:
    python -B -X utf8 scripts/tests/test_cjk_search_aliases.py
"""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

from core import BM25, _normalize, detect_domain, search  # noqa: E402


class TestChineseInteractionSearchAliases(unittest.TestCase):
    def test_interaction_queries_rank_the_specific_guideline_first(self):
        cases = {
            "键盘焦点": "Focus States",
            "键盘焦点可见": "Focus States",
            "Tab键盘导航": "Keyboard Navigation",
            "弹窗关闭后恢复焦点": "Modal Dialog Focus",
            "关闭对话框后，焦点返回到按钮": "Modal Dialog Focus",
            "關閉彈窗後恢復焦點": "Modal Dialog Focus",
            "输入法回车": "IME Composition Enter",
            "表单校验": "Inline Validation",
            "表单错误汇总": "Focusable Error Summary",
            "表单提交失败保留输入": "Preserve Input After Failed Submit",
            "防止重复提交": "Loading Buttons",
            "批量操作": "Bulk Actions",
        }
        for query, issue in cases.items():
            with self.subTest(query=query):
                result = search(query, domain="ux", max_results=1)
                self.assertEqual([row["Issue"] for row in result["results"]], [issue])

    def test_feedback_and_interaction_routing(self):
        cases = {
            "上传失败重试": "Error Recovery",
            "文件上传失败后重试": "Error Recovery",
            "上傳失敗重試": "Error Recovery",
            "上传进度": "Progress Indicators",
            "下载进度条": "Progress Indicators",
            "按钮加载状态": "Loading Buttons",
            "按钮加载中": "Loading Buttons",
            "防止重复点击": "Loading Buttons",
            "表单防止重复提交": "Loading Buttons",
            "按钮提交中": "Loading Buttons",
            "表单正在提交": "Submit Feedback",
            "提交中": "Submit Feedback",
            "复制成功提示": "Success Feedback",
            "链接已复制": "Success Feedback",
            "複製成功後提示": "Success Feedback",
            "保存成功的提示": "Success Feedback",
            "密码显示隐藏": "Password Visibility",
            "查看密码": "Password Visibility",
            "点击小眼睛显示密码": "Password Visibility",
            "切換密碼顯示": "Password Visibility",
            "上传失败后再试": "Error Recovery",
            "网络出错重新尝试": "Error Recovery",
            "拖拽上传": "Dragging Movements",
            "操作撤销": "Undo for Reversible Actions",
            "自动补全": "Autocomplete",
            "搜索无结果": "No Results",
        }
        for query, issue in cases.items():
            with self.subTest(query=query):
                self.assertEqual(detect_domain(query), "ux")
                self.assertEqual(search(query, max_results=1)["results"][0]["Issue"], issue)

    def test_other_password_tasks_and_gallery_only_queries_do_not_match(self):
        for query in ("查看密码强度", "查看密码策略", "显示密码要求", "重置密码", "聊天输入框自动扩高"):
            with self.subTest(query=query):
                self.assertEqual(search(query, domain="ux", max_results=1)["results"], [])

    def test_focus_queries_route_to_ux(self):
        for query in ("键盘焦点", "弹窗关闭后恢复焦点"):
            with self.subTest(query=query):
                self.assertEqual(detect_domain(query), "ux")


class TestCjkProductSearchAliases(unittest.TestCase):
    def test_exact_cjk_product_queries_from_issue_609(self):
        ecommerce_zh = search("电商", domain="product", max_results=3)
        self.assertGreater(ecommerce_zh["count"], 0)
        self.assertEqual(ecommerce_zh["results"][0]["Product Type"], "E-commerce")

        ecommerce_ja = search("ECサイト", domain="product", max_results=3)
        self.assertGreater(ecommerce_ja["count"], 0)
        self.assertEqual(ecommerce_ja["results"][0]["Product Type"], "E-commerce")

        analytics_zh = search("分析仪表盘", domain="product", max_results=3)
        self.assertGreater(analytics_zh["count"], 0)
        self.assertEqual(analytics_zh["results"][0]["Product Type"], "Analytics Dashboard")

    def test_compound_cjk_queries_without_spaces_match_products(self):
        for query in ("电商网站", "アパレルECサイト", "在线教育平台", "医療クリニック", "分析ダッシュボード"):
            with self.subTest(query=query):
                result = search(query, domain="product", max_results=3)
                self.assertGreater(result["count"], 0, f"expected hits for {query}")

    def test_auto_domain_routing_handles_cjk_product_queries(self):
        self.assertEqual(detect_domain("电商"), "product")
        self.assertEqual(detect_domain("ECサイト"), "product")

    def test_ascii_boundary_guard_and_unrelated_cjk_abstention(self):
        self.assertNotIn("ecommerce", _normalize("specサイト".lower()))
        self.assertEqual(search("天气预报", domain="product", max_results=3)["count"], 0)

        # Existing English boundary behavior stays intact
        tokens = BM25().tokenize("nav navigation navbar")
        self.assertIn("navigation", tokens)
        self.assertIn("navbar", tokens)
        self.assertNotIn("navigationigation", tokens)
        self.assertNotIn("navigationbar", tokens)


if __name__ == "__main__":
    unittest.main(verbosity=2)
