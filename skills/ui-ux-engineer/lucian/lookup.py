"""离线检索 Lucian 中文组件，按编号读取单项源码。"""
import argparse
import json
from pathlib import Path
import re
from zipfile import ZipFile


# 动作词不能退化成泛指对象，例如“下载”不能只凭“文件”命中上传组件。
SYNONYMS = {
    "下载": ("download",),
    "出错": ("失败", "错误"),
    "失败": ("错误", "error"),
    "自动增高": ("auto-grow", "autogrow"),
    "下拉框": ("下拉选择", "listbox"),
}


def terms(catalog, query):
    """按图库词汇拆分连续中文，不能完整切分的词保留原文。"""
    vocabulary = set(catalog["aliases"]) | set(SYNONYMS) | {"下拉", "拖放", "显示", "提交"}
    vocabulary.update(tag for row in catalog["items"] for tag in row["tags"])
    vocabulary.update(part for row in catalog["items"] for part in row["category"].split("·"))
    max_length = max(map(len, vocabulary))
    result = []
    for word in re.findall(r"[\u4e00-\u9fff]+|[a-z0-9]+(?:[-_][a-z0-9]+)*", query.casefold()):
        if not re.fullmatch(r"[\u4e00-\u9fff]{4,}", word):
            result.append(word)
            continue
        # 只接受能覆盖整段的拆分，保留未知词中的限制条件。
        parts = {len(word): []}
        for i in reversed(range(len(word))):
            for end in range(i + 2, min(i + max_length, len(word)) + 1):
                if end in parts and word[i:end] in vocabulary:
                    parts[i] = [word[i:end], *parts[end]]
                    break
            if i and word[i] in "后的时并再" and i + 1 in parts:
                parts.setdefault(i, parts[i + 1])
        result.extend(parts.get(0, [word]))
    return list(dict.fromkeys(result))


def normalize(text):
    return " ".join(text.casefold().replace("-", " ").split())


def search(catalog, query, limit=3):
    return rank(catalog, terms(catalog, query), limit, normalize(query))


def rank(catalog, words, limit, phrase=""):
    if not words:
        return []
    aliases = {**catalog["aliases"], **SYNONYMS}
    variants = {word: {normalize(word), *map(normalize, aliases.get(word, []))} for word in words}
    # 优先匹配完整的交互标签，例如 chat-input 或 loading-button。
    combined = "".join(words)
    phrases = {normalize(a) for name, values in aliases.items() if name in combined and len(words) > 1
               for a in values if " " in a}
    if combined in ("下拉", "下拉框", "下拉列表"):
        phrases.add("下拉选择")
    if len(words) == 2:
        for first in variants[words[0]]:
            for second in variants[words[1]]:
                phrases.update((first + " " + second, second + " " + first))
    exact, matches = [], []
    for row in catalog["items"]:
        names = (normalize(row["title"]), normalize(row["english"]))
        if phrase and phrase in names:
            exact.append(row)
            continue
        tags = {normalize(t) for t in row["tags"]}
        details = (row["summary"] + " " + row["hint"]).casefold()
        order = []
        for word in words:
            key = normalize(word)
            if any(key in name for name in names):
                order.append(0)
            elif key in tags:
                order.append(1)
            elif any(key in t for t in tags):
                order.append(2)
            elif key in details or key in row["category"] or any(
                alias in tags and any(alias in name for name in names)
                for alias in variants[word]
            ):
                order.append(3)
            elif tags & variants[word]:
                order.append(4)
            else:
                break
        else:
            matches.append(((not bool(tags & phrases), sum(order)), row))
    if exact:
        return exact[:limit]
    matches.sort(key=lambda pair: pair[0])
    return [row for _, row in matches[:limit]]


def excerpt(summary, words):
    sentences = re.split(r"(?<=[。！？])", summary)
    sentence = max(sentences, key=lambda s: sum(w in s.casefold() for w in words))
    return sentence if len(sentence) <= 52 else sentence[:52] + "…"


def preview(archive, item, target):
    tokens = archive.read("tokens.css").decode()
    license_text = archive.read("LICENSE").decode()
    with target.open("x", encoding="utf-8") as out:
        out.write(f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{item['credit']}
<!-- {license_text} -->
<style>{tokens}
body{{background:var(--ux-page)}}
{item['css']}</style>
<body>{item['html']}
<script>{item['js']}</script></body></html>""")
    print(target.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="中英文关键词、编号或带 #编号 的图库链接")
    parser.add_argument("-n", "--limit", type=int, choices=(1, 2, 3), default=3, help="最多返回几条摘要")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--part", choices=["html", "css", "js", "code"])
    mode.add_argument("--preview", type=Path, help="另存为新的独立 HTML 示例")
    args = parser.parse_args()
    query = " ".join(args.query).strip()
    number = re.fullmatch(r"(?:(?:https?://[^#]+)?#)?([0-9]{1,3})", query)
    with ZipFile(Path(__file__).with_name("gallery.zip")) as archive:
        if query == "tokens" and not (args.part or args.preview):
            print(archive.read("tokens.css").decode())
            return
        if number:
            key = number[1].zfill(3)
            if key + ".json" not in archive.namelist():
                parser.error(f"本地图库无 #{key}，请核对原链接或编号")
            if args.part or args.preview:
                item = json.loads(archive.read(key + ".json"))
                if args.preview:
                    preview(archive, item, args.preview)
                else:
                    print(item["credit"])
                    if args.part == "code":
                        print(f"<style>{item['css']}</style>{item['html']}\n<script>{item['js']}</script>")
                    else:
                        print(item[args.part].strip())
                return
        elif args.part or args.preview:
            parser.error("读取源码或预览时请指定一个组件编号")

        catalog = json.loads(archive.read("index.json"))
        if number:
            row = next(row for row in catalog["items"] if row["id"] == key)
            print(f"#{key} {row['title']} · {row['summary']}")
            print(row["hint"], f"https://uxui.skyagentai.xyz/#{key}")
            return
        words = terms(catalog, query)
        rows = rank(catalog, words, args.limit, normalize(query))
        if not rows:
            if len(words) == 2:
                groups = [rank(catalog, [w], 1) for w in words]
                if all(groups):
                    print("未找到同时匹配的组件。分项参考：")
                    for word, (item,) in zip(words, groups):
                        print(f"{word} · #{item['id']} {item['title']}")
                    return
            print("无匹配。请改用组件名或动作短词。")
        for row in rows:
            print(f"#{row['id']} {row['title']} · {excerpt(row['summary'], words)}")


if __name__ == "__main__":
    main()
