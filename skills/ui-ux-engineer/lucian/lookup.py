"""离线检索 Lucian 中文组件，按编号读取单项源码。"""
import argparse
import json
import re
from itertools import combinations, product
from pathlib import Path
from zipfile import ZipFile

# 只替换含义明确的说法。失败、重试、业务对象等约束必须保留。
EXPRESSIONS = (
    (r"没(?:有)?传上(?:去|来)?", "上传失败"),
    (r"没(?:有)?成功|不成功", "失败"),
    (r"重新上传|重传", "上传重试"),
    (r"拖(?:动|进[去来]?|过[去来]|到(?:这|那)里|入|放)", "拖拽"),
    (r"再试(?:一[次下])?|重新尝试|重来一次", "重试"),
    (r"填错|输错|出错|报错", "错误"),
    (
        (r"(?:根据|跟随|跟着|随着?)?(?:输入内容|内容|文字|字数|输入)?(?:自动?|自己)?"
         r"(?:扩高|变高|撑高|长高|增高|升高|增加高度|调整高度|高度自适应)"),
        "自动增高",
    ),
    (r"(?:聊天|对话|消息)(?:输入)?框", "聊天输入框"),
    (r"(?:评论|回复)(?:输入)?框", "回复输入框"),
    (r"加载中|载入中?|转圈圈?|转菊花", "加载"),
    (r"正在提交|提交中", "提交加载"),
    (r"打[勾钩]|对钩|勾号|变成勾", "对勾"),
    (r"抖一下|抖一抖|晃动", "抖动"),
    (r"拷贝|复制到剪[贴切]板", "复制"),
    (r"(?:显示)?已复制|复制(?:好了?|完成)", "复制成功"),
    (r"密码(?:输入)?框", "密码"),
    (r"登陆", "登录"),
    (r"登录页(?:面)?", "登录"),
    (r"手机(?:短信)?验证码", "短信验证码"),
    (r"(?:整[串段个]|一次性?|全部|直接)?(?:粘贴|贴上|粘上|黏贴)", "粘贴"),
    (r"下拉框|下拉列表", "下拉"),
    (r"(?:一次)?选(?:好几个|多个|多项)|多项选择", "多选"),
    (r"收起来?|缩起来?|折起来|折叠起来", "折叠"),
    (r"侧栏", "侧边栏"),
)

# 图库标签和说明可用不同的词描述同一个行为。
SYNONYMS = {
    "下载": ("download",),
    "失败": ("错误", "error"),
    "成功": ("已复制", "success", "完成时"),
    "显隐": ("显示密码", "露出密码", "密码可见性", "眼睛"),
    "短信": ("短信验证", "otp"),
    "自动增高": ("auto-grow", "autogrow", "逐行长高", "平滑地增长"),
    "多行": ("textarea", "文本域"),
    "下拉": ("下拉选择", "listbox"),
    "对勾": ("勾号", "checkmark"),
    "加载": ("loading", "载入", "spinner", "旋转圆环"),
    "提交": ("发布", "submit"),
    "回复": ("评论", "reply"),
}

# 这些词只在整段其余部分都能识别时作连接词处理。
CONNECTORS = re.compile(
    r"请|帮我|给我|我想要?|想要?|(?:给|找|加|有|来)个|找|一个|"
    r"能不能|能否|可不可以|可以|会不会|有没有|一下|一点|顺便|要有|"
    r"打字多了|输入的|点完|点按|弹出|弹个|变成|进入|出现|显示出|"
    r"[的之后时并再完了能吗里在把让给点会可就]"
)


def canonical(query):
    text = query.casefold()
    for pattern, replacement in EXPRESSIONS:
        text = re.sub(pattern, replacement, text)
    if "输入框" in text:
        text = re.sub(r"(?:输入|打字|字|内容)越多", "", text).replace("越高", "自动增高")
    if "密码" in text:
        text = re.sub(r"(?:查看|显示|看)(?=密码(?:强度|规则|要求))|显示(?=错误|提示|成功|失败)", "", text)
        text = re.sub(r"(?:打开|关闭)?密码可见性?", "密码显隐", text)
        text = re.sub(r"(?:切换)?(?:显示|隐藏|查看|看清?|可见性?|明文|密文|显隐|小?眼睛)(?:切换)?", "显隐", text)
        text = re.sub(r"显隐[或和与]?显隐", "显隐", text)
    return text


def terms(catalog, query):
    """按图库词汇拆分连续中文，不能完整切分的词保留原文。"""
    vocabulary = set(catalog["aliases"]) | set(SYNONYMS) | {
        "拖放", "显示", "命令", "图标", "清空", "抖动", "字数", "发布", "状态", "效果",
        "找回", "自动", "一键",
    }
    vocabulary.update(tag for row in catalog["items"] for tag in row["tags"])
    vocabulary.update(part for row in catalog["items"] for part in row["category"].split("·"))
    max_length = max(map(len, vocabulary))
    result = []
    for word in re.findall(r"[\u4e00-\u9fff]+|[a-z0-9]+(?:[-_][a-z0-9]+)*", canonical(query)):
        if not re.fullmatch(r"[\u4e00-\u9fff]+", word):
            result.append(word)
            continue
        # 只接受能覆盖整段的拆分，避免把“上传未知动作”当成上传。
        parts = {len(word): []}
        for i in reversed(range(len(word))):
            for end in range(i + 2, min(i + max_length, len(word)) + 1):
                if end in parts and word[i:end] in vocabulary:
                    parts[i] = [word[i:end], *parts[end]]
                    break
            connector = CONNECTORS.match(word, i)
            if connector and connector.end() in parts:
                parts.setdefault(i, parts[connector.end()])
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
    # 泛词可以补充排名，不能挤掉对象和动作。精确标题始终优先。
    core = [w for w in words if w not in {"状态", "效果", "组件", "反馈", "提示", "点击", "一键", "显示"}] or words
    combined = "".join(core)
    phrases = {normalize(a) for name, values in aliases.items() if len(core) > 1 and name in combined
               for a in values if " " in a}
    if combined == "下拉":
        phrases.add("下拉选择")
    # 组合标签如 loading-button 在“发布按钮转圈，成功打勾”中仍有优先权。
    for first, second in combinations(core, 2):
        for a, b in product(variants[first], variants[second]):
            phrases.update((a + " " + b, b + " " + a))

    exact, matches = [], []
    for row in catalog["items"]:
        names = (normalize(row["title"]), normalize(row["english"]))
        if phrase and phrase in names:
            exact.append(row)
            continue
        tags = {normalize(t) for t in row["tags"]}
        details = (row["summary"] + " " + row["hint"]).casefold()
        cost = 0
        context = 0
        for word in words:
            key = normalize(word)
            if word not in core:
                context += int(key in details or key in row["category"] or
                               any(key in field for field in (*names, *tags)))
            elif any(key in name for name in names):
                continue
            elif key in tags:
                cost += 1
            elif any(key in t for t in tags):
                cost += 2
            elif key in details or key in row["category"] or any(
                a in tags and any(a in name for name in names) for a in variants[word]
            ) or any(
                a in details or any(a in name for name in names) for a in SYNONYMS.get(word, ())
            ):
                cost += 3
            elif tags & variants[word]:
                cost += 4
            else:
                break
        else:
            matches.append(((not bool(tags & phrases), cost, -context), row))
    if exact:
        return exact[:limit]
    matches.sort(key=lambda pair: pair[0])
    return [row for _, row in matches[:limit]]


def excerpt(summary, words):
    sentences = re.split(r"(?<=[。！？])", summary)

    def relevance(sentence):
        return sum(w in sentence or any(a in sentence for a in SYNONYMS.get(w, ())) for w in words)

    sentence = max(sentences, key=relevance)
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
            # 组合控件可分项参考，失败、成功等状态不能脱离对应操作。
            if len(words) == 2 and not {"失败", "错误", "成功", "重试", "加载"}.intersection(words):
                groups = [(word, rank(catalog, [word], 1)) for word in words]
                if all(matches for _, matches in groups):
                    print("未找到同时匹配的组件。分项参考：")
                    for word, (item,) in groups:
                        print(f"{word} · #{item['id']} {item['title']}")
                    return
            print("无匹配。请改用组件名或动作短词。")
        for row in rows:
            print(f"#{row['id']} {row['title']} · {excerpt(row['summary'], words)}")


if __name__ == "__main__":
    main()
