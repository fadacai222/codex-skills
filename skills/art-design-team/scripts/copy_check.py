"""查文案里的 AI 腔和大白话，或把新稿和同类真实文案混成盲读材料。

scan 只列需要人看的地方，不打分，也不判断是谁写的。
pack 把给读稿人的材料放进 review/，答案默认写到 ~/.codex/blind-keys/，不在本轮目录里。

  python -B -X utf8 copy_check.py scan index.html
  python -B -X utf8 copy_check.py pack round-01 --ours new.txt --real real.txt
"""

import argparse
import json
import random
import re
import secrets
import statistics
import sys
from html.parser import HTMLParser
from pathlib import Path

HAN = r"\u4e00-\u9fff"
HEADS = {"h1", "h2", "h3", "h4", "h5", "h6"}
BLOCKS = HEADS | {"p", "li", "button", "td", "th", "label", "summary", "legend", "figcaption",
                  "option", "dt", "dd", "blockquote", "div", "section", "article", "header",
                  "footer", "nav", "main", "form", "fieldset", "table", "tr", "ul", "ol", "title"}
ATTRS = ("placeholder", "alt", "title", "aria-label")
STRINGS = re.compile(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`")

# 每条：名称、怎么处理、正则。命中只说明要回到上下文看一眼。
ZH = [
    ("先否定再肯定", "读者没有这种误解时，直接说后半句",
     (r"(?<!是)不(?:只|仅|单|光)?是[^。！？；\n]{1,22}(?:而是|更是|是)|不(?:仅|只|光|单)仅?[^。！？；\n]{1,22}(?:更|还|也)"
      r"|与其[^。！？\n]{1,20}不如|没有[^，。\n]{1,8}，(?:也)?没有[^，。\n]{1,8}，只")),
    ("无需某某即可", "写明需要哪一步操作",
     r"(?:无需|无须|不必|不用|告别)[^。！？\n]{1,14}(?:即可|就能|便可|便能)"),
    ("三个一组", "三项各有所指才保留，凑数的删到一两项",
     (r"(?<![、，\w])(?:[^、，。！？；：“”《》\s]{2,6}([、，]))[^、，。！？；：“”《》\s]{2,6}(?:\1|和|与|及)[^、，。！？；：“”《》\s]{2,6}"
      r"(?=[，。！？\s]|$)(?![、，][^、，。！？；：\s]{2,6}(?:[、，。！？]|$))")),
    ("连环问句开场", "保留一个，或者直接陈述", r"[^。！？\n]{2,16}？\s*[^。！？\n]{2,16}？"),
    ("空词", "换成事实、数字或动作，换不出来就删去",
     (r"赋能|助力|打造|一站式|全方位|全链路|无缝|极致|[尽畅乐]享|轻松|随时随地|触手可及|尽在掌握|安心|守护|陪伴"
      r"|见证|解锁|探索|开启[^，。]{0,8}(?:之旅|新)|重新定义|不止于|每一(?:次|份|个|刻|步|寸)|[那这]一刻|美好|有温度"
      r"|初心|匠心|旅程|新篇章|新时代|(?:无限|更多)可能|时光|让[^，。\n]{1,8}更(?:加)?[^，。\n]{1,5}"
      r"|智能(?:识别|推荐|匹配|合并|分析|管理)|简约而不简单")),
    ("广告熟语", "已成套语，写明具体发生什么",
     r"无处(?:遁形|可藏)|一[^，。\s]便知|专为[^，。]{1,10}(?:打造|设计|而生)|从容应对|尽收眼底|千头万绪|稳健如磐|不二之选|理想之选|保驾护航|匠心之作"),
    ("公文套话", "写明影响谁、现在做什么、何时恢复",
     r"部分批次|部分用户|高度重视|深表歉意|带来的?不便|敬请(?:谅解|期待)|理解与支持|相关部门|进一步(?:加强|提升|优化)"),
    ("没出处的大数", "写明口径和来源，否则不用",
     r"99(?:\.\d+)?\s*%|100\s*%|\d[\d,]*\s*(?:万|亿)?\+|(?:提升|提高|节省)\s*\d+\s*(?:%|倍)"),
    ("破折号", "常被当作 AI 的标志，换成句号或逗号", r"——"),
    ("口语和网络语", "换成书面说法，信息要更准，不只是换词",
     (r"压根|头一回|往后(?=就|都|再)|回头(?=你|再|自己)|[够找用摸]不(?:着|到了)|没辙|没救|咱|甭|咋|啥|玩意儿?|搞定|靠谱|给力|妥妥|真香"
      r"|拿捏|种草|薅|躺赢|手滑|手欠|省得|免得|[哪这那]儿|[^，。！？\s]{0,3}久了|(?:一下|一回|这样|直接[^，。]{0,3})就[行好]|[^，。！？]就(?:行|得了|完事)(?=[，。！？]|$)"
      r"|再(?![次度])[^，。！？]{1,4}也[^，。！？]{1,5}(?=[，。！？]|$)|行不行|好[轻方][松便](?=[，。！？]|$)"
      r"|yyds|绝绝子|家人们|宝宝们|宝子|老铁|小伙伴|(?<![父母双相至探乡])亲[，~]|谁懂|狠狠|[嘛呗啦哟咯](?=[，。！？~]|$)|[~～]{1,}$")),
    ("广告法高风险词", "核对《广告法》第九条与实测出处，无依据须删除",
     r"(?:最(?:佳(?!实践)|大(?!容量|文件|尺寸|支持|并发|要求|配置|版本|权限|更新|动态|文档|\s*\d)|[低高新](?!容量|文件|尺寸|支持|并发|要求|配置|版本|权限|更新|动态|文档)|[好强优廉省快全])|第[一1](?!步|页|行|版|次|天|条|张|时间|期|季|章|节)|唯[一1](?!标识|[Ii][Dd]|键|索引|值|入口)|顶级|顶配|国家级|世界级|全球首[创发]|全网最|销量冠军|极品|绝无仅有|史无前例|100\s*%\s*有效|根治|包过|零风险)"),
    ("空泛报错", "写明具体原因和用户下一步做什么",
     r"(?:操作失败|网络异常|系统错误|请求失败|加载失败|出错了|未知错误)(?![：:]\s*\S)(?:[，。！!]*请稍后再试)?"),
]
EN = [
    ("not X but Y", "drop the setup, say the second half",
     r"(?i:\b(?:not|isn't|aren't|more than)\s+(?:just|only|merely|simply)\b[^.!?\n]{1,60})"),
    ("No X. No Y. Just Z.", "say what it does", r"\bNo \w+[^.!?\n]{0,20}[.,] [Nn]o \w+[^.!?\n]{0,20}[.,] (?:[Jj]ust|[Oo]nly)"),
    ("three beats", "keep only the ones that carry a fact", r"\b[A-Z]\w+\. [A-Z]\w+\. [A-Z]\w+\."),
    ("Your X. Your Y.", "one plain sentence", r"\b(?!No\b)([A-Z]\w*) \w+\. \1 \w+\."),
    ("stock words", "swap for a fact, a number or an action",
     (r"(?i:\b(?:seamless(?:ly)?|effortless(?:ly)?|elevate|unlock|unleash|empower|supercharge|game-chang\w+|cutting-edge"
      r"|robust|delve|tapestry|testament|at your fingertips|peace of mind|hassle-free|next level|look no further"
      r"|say goodbye to|we've got you covered|whether you're|in today's)\b)")),
    ("em dash", "readers now distrust it; use a full stop or comma", r"—"),
]


class Page(HTMLParser):
    """按块收文字，行内标签并回所在的块。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack, self.skip = [], [], None

    def flush(self):
        if self.stack:
            tag, line, parts = self.stack[-1]
            text = re.sub(r"\s+", " ", "".join(parts)).strip()
            if text:
                self.out.append((line, "标题" if tag in HEADS else "正文", text))
            parts.clear()

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = (tag, dict(attrs).get("type", ""))
            return
        for key, value in attrs:
            if key in ATTRS and value and value.strip():
                self.out.append((self.getpos()[0], "属性", value.strip()))
        if tag in BLOCKS:
            self.flush()
            self.stack.append((tag, self.getpos()[0], []))

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = None
        elif tag in BLOCKS and any(t == tag for t, _, _ in self.stack):
            while self.stack:
                self.flush()
                if self.stack.pop()[0] == tag:
                    break

    def handle_data(self, data):
        if self.skip:
            if self.skip[0] == "script" and "json" not in self.skip[1]:
                self.out += strings(data, self.getpos()[0])
        elif self.stack:
            self.stack[-1][2].append(data)


def strings(code, first=1):
    """脚本里的中文字符串也是页面文案。去掉标签和变量再收。"""
    found = []
    for m in STRINGS.finditer(code):
        text = next(g for g in m.groups() if g is not None)
        if not re.search(f"[{HAN}]", text) or text.lstrip().startswith("<svg"):
            continue
        line = first + code.count("\n", 0, m.start())
        for piece in re.split(r"<[^>]*>", re.sub(r"\$\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", "…", text)):
            piece = piece.strip(" …\\n")
            if re.search(f"[{HAN}]", piece):
                found.append((line, "脚本", piece))
    return found


def read(path):
    text = path.read_text(encoding="utf-8-sig")
    kind = path.suffix.lower()
    if kind in {".html", ".htm"}:
        page = Page()
        page.feed(text)
        page.close()
        while page.stack:
            page.flush()
            page.stack.pop()
        return page.out
    if kind in {".js", ".ts", ".jsx", ".tsx", ".vue", ".json", ".php"}:
        return strings(text)
    out, fence = [], False
    for n, raw in enumerate(text.splitlines(), 1):
        if raw.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence or not raw.strip() or re.fullmatch(r"[\s|:\-]+", raw):
            continue
        head = re.match(r"\s*#{1,6}\s+(.*)", raw)
        line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)|[*`]", lambda m: m.group(1) or "", head.group(1) if head else raw)
        for cell in (line.split("|") if "|" in line and not head else [line]):
            cell = re.sub(r"^\s*(?:[-+>]|\d+[.)])\s+", "", cell).strip()
            if cell:
                out.append((n, "标题" if head else "正文", cell))
    return out


def scan(path):
    blocks = read(path)
    whole = "".join(t for _, _, t in blocks)
    chinese = len(re.findall(f"[{HAN}]", whole)) * 2 > len(re.findall(r"[A-Za-z]", whole))
    heads = [(n, t) for n, k, t in blocks if k == "标题"]
    report = []
    if chinese:
        pairs = [(n, t) for n, t in heads if re.fullmatch(r"[^，。！？：]{2,10}，[^，。！？：]{2,10}。?", re.sub(r"\s", "", t))]
        if len(pairs) > 1:
            report.append((f"标题“前半句，后半句”有 {len(pairs)} 条", "一页最多保留一条，其余改写", pairs))
        equals = [(n, t) for n, t in heads if re.fullmatch(r"[^，。！？：]{1,8}(?:就是|是)[^，。！？：]{1,8}", t)]
        if len(equals) > 2:
            report.append((f"标题“甲是乙”有 {len(equals)} 条", "比喻成了目录，直接写功能名称", equals))
        tails, many = [], 0
        for n, k, t in blocks:
            parts = [s for s in re.findall(r"[^。！？]+[。！？]", t)]
            if k != "标题" and len(parts) > 1:
                many += 1
                if len(parts[-1]) <= 13 and not re.search(r"[\d？]", parts[-1]):
                    tails.append((n, t if len(t) < 60 else "…" + "".join(parts[-2:])))
        if len(tails) > 2 and len(tails) * 3 > many:
            report.append((f"{many} 段里有 {len(tails)} 段用短句收尾", "逐段删去最后一句，意思不变就不保留", tails))
        size = [len(s) for _, k, t in blocks if k != "标题" for s in re.findall(r"[^。！？]{4,}[。！？]", t)]
        if len(size) > 11 and statistics.pstdev(size) / statistics.mean(size) < 0.35:
            report.append((f"{len(size)} 句话长短差不多，平均 {statistics.mean(size):.0f} 字", "通读一遍，把几句合并或拆开", []))
        names = sorted(set(re.findall(r"《([^》]+)》", whole)))
        if len(names) > 3 and max(map([len(x) for x in names].count, [len(x) for x in names])) * 5 >= len(names) * 3:
            report.append(("书名号里的名字字数太齐", "参照同类产品真实的名称重起，长短不必一致", [(0, "、".join(names))]))
    for name, fix, pattern in ZH if chinese else EN:
        hits = [(n, m.group(0).strip(), t) for n, _, t in blocks for m in re.finditer(pattern, t)]
        if name == "三个一组":
            hits = [h for h in hits if max(map(len, re.split("[、，和与]", h[1]))) - min(map(len, re.split("[、，和与]", h[1]))) < 2]
        if hits:
            report.append((f"{name} {len(hits)} 处", fix, [(n, h if h == t else f"{h}  ← {t[:46]}") for n, h, t in hits]))
    print(f"\n{path.name}：{len(blocks)} 处文字，{len(heads)} 条标题")
    for title, fix, rows in report:
        print(f"\n[{title}] {fix}")
        for n, t in rows:
            print(f"  {'第 ' + str(n) + ' 行  ' if n else ''}{t}")
    if heads:
        print("\n标题竖排通读，句式重复就改：")
        for _, t in heads:
            print(f"  {len(t):>3}  {t}")
    return len(report)


def lines(path):
    """txt 一行一句；md 只取表格第一列。# 开头的行跳过。"""
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".md":
        rows = [r.strip().strip("|").split("|")[0].strip() for r in text.splitlines() if r.lstrip().startswith("|")]
        rows = [r for i, r in enumerate(rows) if not re.fullmatch(r"[:\-\s]+", r)
                and not (i + 1 < len(rows) and re.fullmatch(r"[:\-\s]+", rows[i + 1]))]
    else:
        rows = [r.strip() for r in text.splitlines()]
    return list(dict.fromkeys(r for r in rows if r and not r.startswith("#")))


def pack(out, ours, real, key):
    out = out.resolve()
    key = (key or Path.home() / ".codex" / "blind-keys" / f"{out.name}-{secrets.token_hex(4)}.json").resolve()
    # 读稿人拿到本轮目录或它的上级，也不该碰到答案。
    if key.is_relative_to(out) or out.is_relative_to(key.parent):
        raise ValueError("答案文件不能放在本轮目录内或其上级目录。")
    if key.exists():
        raise ValueError(f"答案文件已存在：{key}")
    mine = lines(ours)
    theirs = [t for t in lines(real) if t not in mine]
    if not mine or len(theirs) * 2 < len(mine):
        raise ValueError(f"新稿 {len(mine)} 句，去重后有效对照 {len(theirs)} 句。对照至少要有新稿的一半，否则看不出误判。")
    deck = [("新稿", t) for t in mine] + [("对照", t) for t in theirs]
    random.SystemRandom().shuffle(deck)
    (out / "review").mkdir(parents=True, exist_ok=False)
    body = "\n".join(f"| {i} | {t.replace('|', '｜')} |  |  |" for i, (_, t) in enumerate(deck, 1))
    (out / "review" / "lines.md").write_text(
        "这些句子来自几份不同的产品页面和帮助文档，比例不告诉你。\n"
        "逐句填“专业 / 大白话 / AI 腔 / 拿不准”，并写出凭哪几个字。题材不算依据。\n\n"
        "| 编号 | 句子 | 归哪类 | 凭哪几个字 |\n|---|---|---|---|\n" + body + "\n", encoding="utf-8")
    key.parent.mkdir(parents=True, exist_ok=True)
    key.write_text(
        json.dumps({i: {"来源": who, "句子": t} for i, (who, t) in enumerate(deck, 1)}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"共 {len(deck)} 句。只把 {out / 'review'} 交给读稿人。")
    print(f"答案文件（结论定下之前勿打开或外传）：{key}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="job", required=True)
    one = sub.add_parser("scan", help="列出要人看的地方")
    one.add_argument("files", type=Path, nargs="+")
    two = sub.add_parser("pack", help="混成盲读材料")
    two.add_argument("out", type=Path, help="新建的本轮目录")
    two.add_argument("--ours", type=Path, required=True, help="新稿，一行一句")
    two.add_argument("--real", type=Path, required=True, help="同类产品的真实文案，txt 一行一句，或 md 表格第一列")
    two.add_argument("--key", type=Path, help="答案文件位置，默认在 ~/.codex/blind-keys/")
    args = parser.parse_args()
    try:
        if args.job == "pack":
            return pack(args.out, args.ours, args.real, args.key)
        found = sum(scan(p) for p in args.files)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"\n共 {found} 类线索。线索不等于毛病，没有线索也不等于过关，最后看盲读。")


if __name__ == "__main__":
    main()
