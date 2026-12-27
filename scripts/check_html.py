#!/usr/bin/env python3
"""Static compatibility checker for WeChat Official Account inline article HTML.

Pure Python standard library. Checks the layout pitfalls observed in real WeChat
draft imports: filtered tags, span-wrapped image sliders, nested/mismatched
paragraphs, bare citation numbers, and base64 images.

Usage:
    python check_html.py <html-file> [--for-upload]

Exit codes:
    0  no ERROR (WARN may still be present)
    1  at least one ERROR
    2  usage / IO error
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
FORBIDDEN_TAGS = {"style", "svg", "script", "sup", "pre", "link", "iframe", "form"}

SUP_SPAN = re.compile(r'<span\b[^>]*vertical-align\s*:\s*super[^>]*>\[\d+(?:,\d+)*\]</span>', re.I)
CELL_SPAN = re.compile(r'<span\b[^>]*color\s*:\s*#8a94a6[^>]*>\[\d+(?:,\d+)*\]</span>', re.I)


def pos_of(text, idx):
    line = text.count("\n", 0, idx) + 1
    col = idx - text.rfind("\n", 0, idx)
    return line, col


class PairChecker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.issues = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        line, col = self.getpos()
        if tag == "p" and any(t == "p" for t, _, _ in self.stack):
            self.issues.append(("ERROR", "nested-p", line, col, "嵌套 <p> 会被微信强行拆开并丢样式"))
        self.stack.append((tag, line, col))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        line, col = self.getpos()
        if not self.stack:
            self.issues.append(("ERROR", "mismatched-tag", line, col, f"多余的 </{tag}>"))
            return
        top, _, _ = self.stack.pop()
        if top != tag:
            self.issues.append(("ERROR", "mismatched-tag", line, col, f"期望 </{top}>，实际 </{tag}>"))

    def close(self):
        super().close()
        for tag, line, col in self.stack:
            self.issues.append(("ERROR", "unclosed-tag", line, col, f"<{tag}> 未闭合"))


def mask_preview_shell(text):
    """Blank out local preview chrome outside <div id="paper">, preserving line/col.

    Local preview builds wrap the article in a <div id="paper"> plus copy buttons
    and <script>; those elements never enter WeChat. Blanking with spaces keeps
    exact line/column offsets for diagnostics on the article body.
    """
    m = re.search(r'<div\b[^>]*id=["\']paper["\'][^>]*>', text, re.I)
    if not m:
        return text
    start = m.end()
    depth = 1
    for dm in re.finditer(r"<(/?)div\b[^>]*>", text[start:], re.I):
        depth += -1 if dm.group(1) else 1
        if depth == 0:
            end = start + dm.start()
            blank = lambda seg: re.sub(r"[^\n]", " ", seg)
            return blank(text[:start]) + text[start:end] + blank(text[end:])
    return text


def mask_inline_code(text):
    """Blank out <code>...</code> literal examples, preserving line/col.

    Articles that explain WeChat compatibility often quote bad patterns such as
    <code>[1][2]</code> or <code>white-space:pre-wrap</code> as counterexamples.
    Those are inline illustrations, not real layout markup, so text-pattern
    rules must ignore them while structure rules keep seeing the original HTML.
    """
    return re.sub(r"(<code\b[^>]*>)(.*?)(</code>)",
                  lambda m: m.group(1) + re.sub(r"[^\n]", " ", m.group(2)) + m.group(3),
                  text, flags=re.S | re.I)


def find_source_boundary(text):
    """Locate the bibliography heading so its plain [n] labels are not flagged."""
    candidates = [
        m.start() for m in re.finditer(r"(?:<strong[^>]*>\s*来源\s*</strong>|>\s*来源\s*<|\*\*来源\*\*|#+\s*来源)", text)
    ]
    return max(candidates) if candidates else len(text)


def extract_balanced(text, start, tag):
    """Return the balanced <tag>...</tag> starting at index start."""
    depth = 0
    pat = re.compile(r"<(/?)(%s)\b[^>]*>" % tag, re.I)
    for m in pat.finditer(text, start):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return text[start:m.end()]
        else:
            depth += 1
    return text[start:]


def check(text, for_upload=False):
    issues = []

    def add(level, rule, idx, msg):
        line, col = pos_of(text, idx)
        issues.append((level, rule, line, col, msg))

    # 1. Forbidden tags / class / external links
    tag_hint = {
        "sup": "引用角标改用 span + vertical-align:super",
        "style": "样式必须全部内联到每个标签",
        "svg": "改用 PNG 图片，正文不接受 SVG",
        "script": "交互失效，改为静态呈现",
        "pre": "代码块改为逐行 <p> + &nbsp;",
        "link": "样式全内联，不引外部样式表",
        "iframe": "嵌入内容会被过滤",
        "form": "表单会被过滤",
    }
    for m in re.finditer(r"<(style|svg|script|sup|pre|link|iframe|form)\b", text, re.I):
        tag = m.group(1).lower()
        add("ERROR", "forbidden-tag", m.start(), f"微信会过滤 <{tag}>：{tag_hint[tag]}")
    for m in re.finditer(r"\bclass\s*=", text, re.I):
        add("ERROR", "no-class", m.start(), "微信过滤 class，样式必须全内联")
    for m in re.finditer(r"<a\b", text, re.I):
        add("ERROR", "no-link", m.start(), "微信正文过滤外链与锚点，改为静态文字说明")
    for m in re.finditer(r"white-space\s*:\s*pre-wrap", text, re.I):
        add("ERROR", "pre-wrap", m.start(), "pre-wrap 换行会被吞，代码块改为逐行 <p> + &nbsp;")

    # 2. Image / slider structure (the real WeChat span-leaf failure mode)
    for m in re.finditer(r"<img\b[^>]*>", text, re.I):
        tag = m.group()
        if re.search(r"\bflex\s*:", tag, re.I):
            add("ERROR", "flex-on-img", m.start(), "flex 不能写在 <img> 上；每张图各包一层 <section>")
        src = re.search(r'\bsrc\s*=\s*["\']([^"\']+)', tag, re.I)
        if src:
            url = src.group(1)
            if url.startswith("data:image/"):
                add("ERROR" if for_upload else "WARN", "base64-image", m.start(),
                    "base64 内嵌图推送 API 不认，需先 media/uploadimg 换 mmbiz URL")
            elif not (url.startswith("https://mmbiz.qpic.cn/") or url.startswith("http://mmbiz.qpic.cn/")
                      or url.startswith("IMAGE_URL_") or url.startswith("/") or url.startswith("./")):
                add("WARN", "external-image", m.start(), "非 mmbiz 图床链接，推送前请替换为微信图片 URL")

    for m in re.finditer(r'<span\b[^>]*leaf\s*=\s*""[^>]*>', text, re.I):
        block = extract_balanced(text, m.start(), "span")
        imgs = len(re.findall(r"<img\b", block, re.I))
        if imgs >= 2:
            add("ERROR", "span-leaf-multi-img", m.start(),
                f"微信把 {imgs} 张图包进同一个 <span leaf=\"\">，会破坏横向滑动；每张图各包一层 <section>")

    for m in re.finditer(r"<section\b[^>]*overflow-x\s*:\s*scroll[^>]*>", text, re.I):
        block = extract_balanced(text, m.start(), "section")
        flex_items = len(re.findall(r"<section\b[^>]*flex\s*:\s*0 0 94%", block, re.I))
        imgs = len(re.findall(r"<img\b", block, re.I))
        if imgs >= 2 and flex_items < imgs:
            add("ERROR", "slider-children", m.start(),
                f"横滑容器内有 {imgs} 张图但仅 {flex_items} 个 flex 子项，手机端会竖排无法横滑")

    # 3. Citations: protect the bibliography tail, then flag bare [n]
    boundary = find_source_boundary(text)
    body = text[:boundary]
    body_clean = SUP_SPAN.sub("", body)
    body_clean = CELL_SPAN.sub("", body_clean)
    for m in re.finditer(r"\[\d+\](?:\s*\[\d+\])+", body_clean):
        add("ERROR", "adjacent-citation", m.start(), "连排 [1][2] 应合并为单个上标 [1,2]")
    for m in re.finditer(r"\[\d+\]", body_clean):
        add("ERROR", "bare-citation", m.start(), "裸 [n] 在微信里是普通正文，应改为 span 灰色上标")

    # 4. Meta instructions that WeChat does not preserve
    for m in re.finditer(r"(SVG 母版|点击可放大|按箭头切帧|自己跑一遍：三分钟|回答 Q\d)", text):
        add("WARN", "meta-fluff", m.start(), f"说明性元文案「{m.group()}」在后台不会保留，建议删除")

    # 5. Tag pairing / nested <p>
    parser = PairChecker()
    parser.feed(text)
    parser.close()
    for level, rule, line, col, msg in parser.issues:
        issues.append((level, rule, line, col, msg))

    return sorted(set(issues), key=lambda x: (x[2], x[3], x[1]))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("Usage: python check_html.py <html-file> [--for-upload]")
        return 2
    path = Path(args[0])
    if not path.is_file():
        print(f"File not found: {path}")
        return 2
    text = path.read_text(encoding="utf-8")
    issues = check(mask_inline_code(mask_preview_shell(text)), for_upload="--for-upload" in sys.argv[1:])
    for level, rule, line, col, msg in issues:
        print(f"[{level}] {rule} @ line {line}, col {col}: {msg}")
    err = sum(1 for x in issues if x[0] == "ERROR")
    warn = sum(1 for x in issues if x[0] == "WARN")
    print(f"\nRESULT: ERROR={err} WARN={warn}")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
