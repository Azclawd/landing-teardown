"""Shared helpers for the landing-teardown checks. Python standard library only."""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

PASS, WARN, FAIL, UNCHECKED = "PASS", "WARN", "FAIL", "UNCHECKED"

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HIDDEN = {"script", "style", "noscript", "template", "svg", "head"}
BLOCK = {"p", "div", "section", "article", "li", "ul", "ol", "header", "footer", "nav", "main", "form", "button",
         "h1", "h2", "h3", "h4", "h5", "h6", "tr", "td", "th", "blockquote", "figure", "figcaption", "br", "label",
         "option", "select", "summary", "details", "dt", "dd"}
ACTION_CLASS = re.compile(r"\b(btn|button|cta)\b", re.I)


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"File not found: {path}")
    except json.JSONDecodeError as err:
        sys.exit(f"{path} is not valid JSON (line {err.lineno}): {err.msg}")


def squash(text):
    """Normalise whitespace, quotes, dashes and case so quoted evidence can be matched."""
    table = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u00a0": " "}
    for old, new in table.items():
        text = text.replace(old, new)
    return re.sub(r"\s+", " ", text).strip().lower()


class PageParser(HTMLParser):
    """Pulls visible text, headings, actions, form fields and images out of HTML."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.text, self.headings = "", [], []
        self.actions, self.fields, self.images, self.ids = [], [], [], {"top"}
        self.links, self.form_issues, self._form = [], [], None
        self._hidden, self._title, self._open = 0, False, []
        self._off = None  # [tag, depth] while inside an element with the hidden attribute

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        self.ids.update(v for v in (a.get("id"), a.get("name") if tag == "a" else "") if v)
        if self._off and tag == self._off[0]:
            self._off[1] += 1
        elif "hidden" in a and not self._off and tag not in VOID:
            self._off = [tag, 1]
        if tag == "title":
            self._title = True
        if tag in HIDDEN:
            self._hidden += 1
        if self._hidden:
            return
        if tag in BLOCK:
            self.text.append("\n")
        if re.fullmatch(r"h[1-6]", tag):
            self._open.append(("heading", tag, int(tag[1]), []))
        elif tag == "button" or (tag == "a" and (ACTION_CLASS.search(a.get("class", "")) or a.get("role") == "button")):
            self._open.append(("action", tag, a.get("href", ""), []))
        elif tag == "a":
            self._open.append(("link", tag, a.get("href", ""), []))
        elif tag == "form":
            self._form = [bool(a.get("action")), 0]
        elif tag == "input" and a.get("type") in ("submit", "button"):
            self.actions.append({"label": a.get("value", ""), "href": ""})
        elif tag in ("input", "select", "textarea") and a.get("type") not in ("hidden",):
            if self._form and not a.get("name"):
                self._form[1] += 1
            self.fields.append({"type": a.get("type", tag),
                                "name": a.get("aria-label") or a.get("name") or a.get("placeholder") or "",
                                "labelled": bool(a.get("aria-label") or a.get("id"))})
        elif tag == "img":
            self.images.append({"src": a.get("src", ""), "alt": a.get("alt") if "alt" in a else None})

    def handle_endtag(self, tag):
        off = bool(self._off)
        if self._off and tag == self._off[0]:
            self._off[1] -= 1
            if not self._off[1]:
                self._off = None
        if tag == "title":
            self._title = False
        if tag in HIDDEN:
            self._hidden = max(0, self._hidden - 1)
            return
        if self._hidden:
            return
        if tag in BLOCK:
            self.text.append("\n")
        if tag == "form" and self._form:
            if not self._form[0]:
                self.form_issues.append("a form has no action, so it saves nothing unless a script handles it")
            if self._form[1]:
                self.form_issues.append(f"{self._form[1]} form fields have no name, so a plain submit would not send them")
            self._form = None
        for i in range(len(self._open) - 1, -1, -1):
            if self._open[i][1] == tag:
                kind, _, extra, buf = self._open.pop(i)
                label = re.sub(r"\s+", " ", "".join(buf)).strip()
                if kind == "heading":
                    self.headings.append({"level": extra, "text": label, **({"hidden": True} if off else {})})
                else:
                    (self.actions if kind == "action" else self.links).append({"label": label, "href": extra, "tag": tag})
                break

    def handle_data(self, data):
        if self._title:
            self.title += data
        if self._hidden:
            return
        self.text.append(data)
        for item in self._open:
            item[3].append(data)


def parse_html(source):
    p = PageParser()
    p.feed(source)
    p.close()
    lines = [re.sub(r"[ \t\r\f]+", " ", ln).strip() for ln in "".join(p.text).split("\n")]
    dead = [f"{a['label'] or 'unnamed'}: {a['href'] or 'no link'}" for a in p.actions + p.links
            if a["href"] == "#" or (a.get("tag") == "a" and not a["href"]) or (a["href"].startswith("#") and a["href"][1:] not in p.ids)]
    return {"title": p.title.strip(), "dead_links": dead, "form_issues": p.form_issues, "headings": p.headings, "actions": p.actions, "fields": p.fields,
            "images": p.images, "text": "\n".join(ln for ln in lines if ln)}


# ---------------------------------------------------------------- colour

def parse_colour(value):
    """Return (r, g, b, a) from #rgb, #rrggbb, #rrggbbaa, rgb() or rgba()."""
    v = value.strip().lower()
    if v.startswith("#"):
        h = v[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8) or re.search(r"[^0-9a-f]", h):
            raise ValueError(f"not a colour: {value}")
        nums = [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]
        return nums[0], nums[1], nums[2], (nums[3] / 255 if len(nums) == 4 else 1.0)
    m = re.fullmatch(r"rgba?\(([^)]+)\)", v)
    if not m:
        raise ValueError(f"not a colour: {value}")
    parts = [x for x in re.split(r"[,\s/]+", m.group(1).strip()) if x]
    rgb = [float(x) for x in parts[:3]]
    alpha = 1.0
    if len(parts) > 3:
        alpha = float(parts[3].rstrip("%")) / (100 if parts[3].endswith("%") else 1)
    return rgb[0], rgb[1], rgb[2], alpha


def flatten(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def luminance(c):
    def lin(x):
        x /= 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


def contrast(fg, bg):
    bg = flatten(bg, (255, 255, 255, 1.0))
    fg = flatten(fg, bg)
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------- output

def result(name, status, detail, items=None):
    return {"check": name, "status": status, "detail": detail, "items": items or []}


def finish(results, as_json=False):
    """Print results. Exit 1 when anything failed, so the checks work in CI."""
    if as_json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"[{r['status']}] {r['check']}: {r['detail']}")
            for item in r["items"]:
                print(f"    - {item}")
    sys.exit(1 if any(r["status"] == FAIL for r in results) else 0)
