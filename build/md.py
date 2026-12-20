"""Minimal markdown -> HTML renderer. Stdlib only.

Pipeline: protect fenced blocks and safe raw-HTML tags with sentinel tokens,
html-escape everything else, then run block -> inline transforms and restore
tokens. Inline code spans and TeX math are stashed the same way so emphasis
markers inside them are never touched.
"""

import html
import re

_SAFE_TAGS = "p|br|img|a|strong|em|code|pre|figure|figcaption|div|span"
# Only double-quoted, benign attributes pass through raw.
_RE_RAWTAG = re.compile(
    rf'<(/?(?:{_SAFE_TAGS}))(?:\s+[a-zA-Z-]+="[^"<>]*")*\s*/?>', re.IGNORECASE
)
_RE_FENCE_OPEN = re.compile(r"^```(\w*)\s*$")
_RE_HEADING = re.compile(r"^(#{1,4})\s+(.*?)\s*$")
_RE_HR = re.compile(r"^(-{3,}|\*{3,}|_{3,})\s*$")
_RE_ITEM = re.compile(r"^([-*]|\d+[.)])\s+(.*)$")
_RE_SUBITEM = re.compile(r"^[ \t]{2,}(?:[-*]|\d+[.)])\s+(.*)$")
_RE_TOKEN_LINE = re.compile(r"^\x00[HF]\d+\x00$")
_RE_CODESPAN = re.compile(r"`([^`\n]+)`")
_RE_MATH_PAREN = re.compile(r"\\\((.+?)\\\)")
_RE_MATH_BRACKET = re.compile(r"\\\[(.+?)\\\]")
_RE_MATH_BLOCK = re.compile(r"\$\$(.+?)\$\$")
_RE_MATH_INLINE = re.compile(r"\$(?!\s)((?:[^$\n\\]|\\.)+?)(?<!\s)\$")
_RE_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+&quot;(.*?)&quot;)?\)")
_RE_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+&quot;(.*?)&quot;)?\)")
_RE_BOLD = re.compile(r"\*\*(?!\s)(.+?)(?<!\s)\*\*")
_RE_ITALIC = re.compile(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)")
_RE_TAG_SPLIT = re.compile(r"(<[^>]+>)")
_RE_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")


def _stash(tokens, html_str):
    key = f"\x00M{len(tokens)}\x00"
    tokens[key] = html_str
    return key


def _tokenize_fences(text):
    lines = text.split("\n")
    out = []
    tokens = {}
    i = 0
    while i < len(lines):
        m = _RE_FENCE_OPEN.match(lines[i])
        if m:
            lang = m.group(1)
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # skip closing fence (or EOF)
            body = html.escape("\n".join(buf), quote=True)
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            key = f"\x00F{len(tokens)}\x00"
            tokens[key] = f"<pre><code{cls}>{body}</code></pre>"
            out.append(key)
        else:
            out.append(lines[i])
            i += 1
    return "\n".join(out), tokens


def _tokenize_rawhtml(text):
    tokens = {}

    def repl(m):
        return _stash(tokens, m.group(0))

    return _RE_RAWTAG.sub(repl, text), tokens


def _inline(s):
    tokens = {}

    s = _RE_CODESPAN.sub(lambda m: _stash(tokens, f"<code>{m.group(1)}</code>"), s)
    s = _RE_MATH_PAREN.sub(lambda m: _stash(tokens, m.group(0)), s)
    s = _RE_MATH_BRACKET.sub(lambda m: _stash(tokens, m.group(0)), s)
    s = _RE_MATH_BLOCK.sub(lambda m: _stash(tokens, m.group(0)), s)
    s = _RE_MATH_INLINE.sub(lambda m: _stash(tokens, m.group(0)), s)

    s = _RE_IMAGE.sub(
        lambda m: f'<img src="{m.group(2)}" alt="{m.group(1)}"'
        + (f' title="{m.group(3)}"' if m.group(3) else "")
        + ">",
        s,
    )
    s = _RE_LINK.sub(
        lambda m: f'<a href="{m.group(2)}"'
        + (f' title="{m.group(3)}"' if m.group(3) else "")
        + f">{m.group(1)}</a>",
        s,
    )

    # Emphasis only on text outside generated tags, so URLs and attributes
    # containing * or _ are never corrupted.
    parts = _RE_TAG_SPLIT.split(s)
    for k, part in enumerate(parts):
        if part.startswith("<"):
            continue
        part = _RE_BOLD.sub(r"<strong>\1</strong>", part)
        part = _RE_ITALIC.sub(r"<em>\1</em>", part)
        parts[k] = part
    s = "".join(parts)

    for key, value in tokens.items():
        s = s.replace(key, value)
    return s


def _cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def _table(lines, i):
    header = _cells(lines[i])
    aligns = []
    for c in _cells(lines[i + 1]):
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append(None)

    def cell(tag, content, align):
        style = f' style="text-align:{align}"' if align else ""
        return f"<{tag}{style}>{_inline(content)}</{tag}>"

    out = ["<table>", "<thead>", "<tr>"]
    out += [cell("th", h, aligns[j] if j < len(aligns) else None) for j, h in enumerate(header)]
    out += ["</tr>", "</thead>", "<tbody>"]
    i += 2
    while i < len(lines) and lines[i].strip().startswith("|"):
        row = _cells(lines[i])
        out.append("<tr>")
        out += [
            cell("td", c, aligns[j] if j < len(aligns) else None)
            for j, c in enumerate(row)
        ]
        out.append("</tr>")
        i += 1
    out += ["</tbody>", "</table>"]
    return "\n".join(out), i


def _list(lines, i):
    ordered = lines[i].lstrip()[0].isdigit()
    item_re = re.compile(r"^(\d+[.)])\s+(.*)$" if ordered else r"^([-*])\s+(.*)$")
    items = []
    while i < len(lines):
        if lines[i].strip() == "":
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            if j < len(lines) and item_re.match(lines[j]) and not lines[j][:1].isspace():
                i = j
                continue
            break
        m = item_re.match(lines[i])
        if m and not lines[i][:1].isspace():
            items.append([m.group(2)])
            i += 1
        elif items and _RE_SUBITEM.match(lines[i]):
            items[-1].append(_RE_SUBITEM.match(lines[i]).group(1))
            i += 1
        else:
            break
    tag = "ol" if ordered else "ul"
    parts = [f"<{tag}>"]
    for content in items:
        li = _inline(content[0])
        if len(content) > 1:
            subs = "".join(f"<li>{_inline(t)}</li>" for t in content[1:])
            li += f"<{tag}>{subs}</{tag}>"
        parts.append(f"<li>{li}</li>")
    parts.append(f"</{tag}>")
    return "\n".join(parts), i


def _starts_block(s):
    return bool(
        s == ""
        or _RE_HEADING.match(s)
        or _RE_HR.match(s)
        or s.startswith("&gt;")
        or _RE_ITEM.match(s)
        or _RE_TOKEN_LINE.match(s)
        or s.startswith("|")
        or s.startswith("```")
    )


def _blocks(text):
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s == "":
            i += 1
            continue
        if _RE_TOKEN_LINE.match(s):
            out.append(s)
            i += 1
            continue
        m = _RE_HEADING.match(s)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{_inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if _RE_HR.match(s):
            out.append("<hr>")
            i += 1
            continue
        if s.startswith("&gt;"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith("&gt;"):
                buf.append(lines[i].strip()[4:].lstrip())
                i += 1
            out.append(f"<blockquote>{_blocks(chr(10).join(buf))}</blockquote>")
            continue
        if not lines[i][:1].isspace() and _RE_ITEM.match(lines[i]):
            html_list, i = _list(lines, i)
            out.append(html_list)
            continue
        if (
            s.startswith("|")
            and i + 1 < len(lines)
            and _RE_TABLE_SEP.match(lines[i + 1])
        ):
            table, i = _table(lines, i)
            out.append(table)
            continue
        buf = [s]
        i += 1
        while i < len(lines) and not _starts_block(lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{_inline(' '.join(buf))}</p>")
    return "\n".join(out)


def render(text):
    text, fenced = _tokenize_fences(text)
    text, rawhtml = _tokenize_rawhtml(text)
    text = html.escape(text, quote=True)
    body = _blocks(text)
    for tokens in (rawhtml, fenced):
        for key, value in tokens.items():
            body = body.replace(key, value)
    return body


if __name__ == "__main__":
    # Self-check: ordering and escaping invariants.
    assert (
        render("[a *b* c](x)") == '<p><a href="x">a <em>b</em> c</a></p>'
    ), render("[a *b* c](x)")
    assert "<strong>not bold</strong>" not in render("`**not bold**`")
    assert "<code>**not bold**</code>" in render("`**not bold**`")
    assert "&lt;script&gt;" in render("<script>alert(1)</script>")
    assert "<iframe" not in render('<iframe src="x"></iframe>')
    assert "<p>x</p>" in render("<p>x</p>")
    assert render("a \\(r^2\\) b") == "<p>a \\(r^2\\) b</p>", render("a \\(r^2\\) b")
    assert '<td style="text-align:center">' in render("| a | b |\n|:---:|---|\n| 1 | 2 |")
    assert "<ol>" in render("1. one\n2. two") and "<ul>" in render("- one\n  - sub")
    assert render("1. a\n\n2. b").count("<ol>") == 1, "loose list must not split"
    assert "&amp;" in render("a & b") and "<strong>b</strong>" in render("**b**")
    h = render("# T\n\n- x\n- y\n\n> q\n\n```\n<b>\n```\n\n| a | b |\n|---|---|\n| 1 | 2 |")
    for frag in ("<h1>T</h1>", "<ul>", "<blockquote>", "<pre><code>", "<table>"):
        assert frag in h, frag
    print("md.py self-check passed")
