#!/usr/bin/env python3
"""Capture a landing page: text, headings, buttons, fields, screenshots and measurements.

  python3 capture_page.py https://example.com --out run/capture
  python3 capture_page.py page.html --out run/capture

Writes page.json always. Writes desktop.png, mobile.png, fold.png and measured.json when Playwright is installed.
Without Playwright it still reads the HTML, and says what it could not measure.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
import json
import re
import struct
import urllib.error
import urllib.request
import zlib
from pathlib import Path

from _lib import contrast, parse_html

MEASURE = r"""
() => {
  const pen = Object.assign(document.createElement('canvas'), {width: 1, height: 1}).getContext('2d', {willReadFrequently: true}), known = {};
  const rgb = c => {                      // color-mix, oklch and friends are not written as 0 to 255, so let the browser convert them
    if (/^rgba?\(/.test(c)) { const m = c.match(/[\d.]+/g).map(Number); return m.length > 3 ? m : [...m, 1]; }
    if (!known[c]) { pen.clearRect(0, 0, 1, 1); pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); const d = pen.getImageData(0, 0, 1, 1).data; known[c] = [d[0], d[1], d[2], d[3] / 255]; }
    return known[c]; };
  const over = (f, b) => [0,1,2].map(i => f[i]*f[3] + b[i]*(1-f[3])).concat(1);
  const lum = c => { const f = x => (x/=255) <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4;
                     return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x,y)+.05)/(Math.min(x,y)+.05); };
  const hex = c => 'rgb(' + c.slice(0,3).map(Math.round).join(', ') + ')';
  const seen = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
                      return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && +s.opacity > .05; };
  const tucked = e => { for (let n = e; n && n !== document.body; n = n.parentElement) { const r = n.getBoundingClientRect(), s = getComputedStyle(n); if (r.width <= 2 || r.height <= 2 || s.clip.startsWith('rect(0') || s.clipPath === 'inset(50%)' || +s.opacity < .05) return true; } return false; };
  const picture = [];
  const backdrops = el => {               // every colour the text could be sitting on
    const layers = []; let solid = false;
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage.includes('url(')) return null;
      const thin = s.backgroundSize.split(' ').some(v => v.endsWith('px') && parseFloat(v) < 6);   // an underline, not a backdrop
      if (s.backgroundImage.includes('gradient') && !thin) {
        const stops = s.backgroundImage.match(/(?:rgba?|color|oklch|oklab|lab|lch)\([^)]+\)/g);
        if (!stops) return null;
        layers.push(stops.map(rgb)); if (stops.map(rgb).every(c => c[3] === 1)) { solid = true; break; }
      }
      const c = rgb(s.backgroundColor);
      if (c[3] > 0) { layers.push([c]); if (c[3] === 1) { solid = !['BODY','HTML'].includes(e.tagName); break; } }
    }
    if (!solid) {                          // something else may be painted behind it, such as a picture or a fixed header's page
      const r = el.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
      if (y > 0 && y < innerHeight && x > 0 && x < innerWidth) {
        const under = document.elementsFromPoint(x, y).filter(n => !n.contains(el) && !el.contains(n));
        if (under.some(n => n.closest('svg,canvas,img,video,picture') || getComputedStyle(n).backgroundImage !== 'none')) return null;
      }
    }
    let base = [[255,255,255,1]];
    for (const l of layers.reverse()) base = l.flatMap(f => base.map(b => over(f, b)));
    return base;
  };
  const pairs = {}, unmeasured = [], hidden = [];
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const t = walk.currentNode.textContent.trim(), e = walk.currentNode.parentElement;
    if (!t || !/[\p{L}\p{N}]/u.test(t) || ['SCRIPT','STYLE','NOSCRIPT','OPTION'].includes(e.tagName) || !seen(e)) continue;
    const s = getComputedStyle(e), bgs = backdrops(e);
    if (!bgs) { const r = e.getBoundingClientRect(); if (r.y >= 0 && r.bottom <= innerHeight) picture.push({name: t.slice(0,60), box: [r.x, r.y, r.width, r.height], colour: rgb(s.color), size_px: parseFloat(s.fontSize), weight: +s.fontWeight || 400}); else unmeasured.push(t.slice(0,60)); continue; }
    const fg = rgb(s.color);
    const worst = bgs.map(b => [ratio(over(fg,b), b), b]).sort((a,b) => a[0]-b[0])[0];
    if (e.closest('svg')) { if (worst[0] < 1.1) continue; }
    else if (tucked(e)) continue;      // written for screen readers on purpose
    else if (parseFloat(s.fontSize) < 6 || worst[0] < 1.1) { hidden.push(t); continue; }
    const p = {name: t.slice(0,60), fg: hex(over(fg, worst[1])), bg: hex(worst[1]),
               size_px: parseFloat(s.fontSize), weight: +s.fontWeight || 400, kind: 'text'};
    pairs[[p.fg,p.bg,p.size_px,p.weight].join('|')] ??= p;
  }
  const targets = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button]')].filter(seen);
  const small = targets.filter(e => { const r = e.getBoundingClientRect(); return (r.width < 24 || r.height < 24) && !tucked(e); })
    .filter(e => !(e.tagName === 'A' && getComputedStyle(e).display === 'inline' && e.parentElement.innerText.trim().length > e.innerText.trim().length + 25))
    .map(e => { const r = e.getBoundingClientRect(); return `${(e.innerText||e.name||e.tagName).trim().slice(0,40)}: ${Math.round(r.width)}x${Math.round(r.height)}`; });
  const unlabelled = [...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(seen)
    .filter(e => !e.labels?.length && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby')).length;
  const words = innerHeight ? [...document.querySelectorAll('body *')].filter(e => !e.children.length && seen(e) && e.getBoundingClientRect().top < innerHeight)
    .map(e => e.innerText).filter(Boolean) : [];
  const res = performance.getEntriesByType('resource');
  return {pairs: Object.values(pairs), unmeasured_text: unmeasured, over_picture: picture, hidden_text: hidden, small_targets: small, target_count: targets.length,
          unlabelled_fields: unlabelled, overflow_px: Math.max(0, document.documentElement.scrollWidth - innerWidth),
          page_height: document.documentElement.scrollHeight, first_screen: words,
          requests: res.length + 1, transfer_kb: Math.round(res.reduce((n,r) => n + (r.transferSize||0), 0)/1024),
          images_without_size: [...document.images].filter(i => !i.getAttribute('width') || !i.getAttribute('height')).length};
}
"""


def fetch(source):
    if re.match(r"https?://", source):
        req = urllib.request.Request(source, headers={"User-Agent": "Mozilla/5.0 (landing-teardown page check)"})
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.read().decode(res.headers.get_content_charset() or "utf-8", errors="replace")
    return Path(source).read_text(encoding="utf-8", errors="replace")


def png_pixels(data):
    """Decode an 8-bit RGB or RGBA PNG. Enough for Playwright's screenshots, with no imaging library."""
    pos, idat, w, h, ch = 8, b"", 0, 0, 3
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR":
            w, h, _, mode = struct.unpack(">IIBB", body[:10])
            ch = 4 if mode == 6 else 3
        elif kind == b"IDAT":
            idat += body
        pos += size + 12
    raw, stride, rows, prev = zlib.decompress(idat), w * ch, [], bytearray(w * ch)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - ch] if i >= ch else 0
            b, c = prev[i], prev[i - ch] if i >= ch else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return w, h, ch, rows


def measure_over_pictures(page, items):
    """Hide the text, look at the real pixels behind it, and keep the worst twentieth."""
    pairs = []
    tag = page.add_style_tag(content="*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}")
    for t in items:
        x, y, w, h = t["box"]
        w, h = min(w, 700), min(h, 220)
        if w < 2 or h < 2:
            continue
        _, _, ch, rows = png_pixels(page.screenshot(clip={"x": x, "y": y, "width": w, "height": h}))
        seen = [tuple(r[i:i + 3]) for r in rows[::4] for i in range(0, len(r) - ch, ch * 6)]
        seen.sort(key=lambda c: contrast(tuple(t["colour"]), c + (1.0,)))
        bg = seen[len(seen) // 20] if seen else (255, 255, 255)
        pairs.append({"name": t["name"] + " (over a picture)", "fg": "rgb({:.0f}, {:.0f}, {:.0f})".format(*t["colour"][:3]),
                      "bg": "rgb({}, {}, {})".format(*bg), "size_px": t["size_px"], "weight": t["weight"], "kind": "text"})
    tag.evaluate("e => e.remove()")
    return pairs


def render(source, out):
    from playwright.sync_api import sync_playwright
    url = source if re.match(r"https?://", source) else Path(source).resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            data = {}
            for name, width, height in (("desktop", 1440, 900), ("mobile", 390, 844)):
                page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
                page.goto(url, wait_until="load", timeout=45000)
                page.wait_for_timeout(1200)
                data[name] = page.evaluate(MEASURE)
                data[name]["pairs"] += measure_over_pictures(page, data[name].pop("over_picture"))
                if name == "desktop":
                    page.screenshot(path=str(out / "fold.png"))
                    html = page.content()
                page.screenshot(path=str(out / f"{name}.png"), full_page=True)
                page.close()
        finally:
            browser.close()
    merged = {"pairs": data["desktop"]["pairs"], "desktop": data["desktop"], "mobile": data["mobile"]}
    known = {(p["fg"], p["bg"], p["size_px"], p["weight"]) for p in merged["pairs"]}
    merged["pairs"] += [p for p in data["mobile"]["pairs"] if (p["fg"], p["bg"], p["size_px"], p["weight"]) not in known]
    for v in ("desktop", "mobile"):
        merged[v].pop("pairs")
    return html, merged


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="URL or HTML file")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    unchecked, html, hidden = [], None, []
    try:
        html, measured = render(args.source, out)
        hidden = [" ".join(t.split()) for t in measured["desktop"]["hidden_text"]]
        (out / "measured.json").write_text(json.dumps(measured, indent=2, ensure_ascii=False), encoding="utf-8")
    except ImportError:
        unchecked.append("Playwright is not installed: no screenshots, contrast, tap target or mobile measurements")
    except Exception as err:  # A blocked or broken page should still leave us with whatever text we can get.
        unchecked.append("Rendering failed: " + (str(err).splitlines() or [type(err).__name__])[0])
    if html is None:
        try:
            html = fetch(args.source)
        except (OSError, urllib.error.URLError) as err:
            raise SystemExit(f"Could not read {args.source}: {err}.\nOpen it with a browser or web-reading tool, save its exact content as <run>/capture/source.html, and run this on that file. If nothing can open it, ask for screenshots.")
    page = parse_html(html)
    # Text a visitor cannot see is not evidence. Keep it apart so nobody quotes it as page copy.
    page["hidden_text"] = hidden
    page["text"] = "\n".join(ln for ln in page["text"].split("\n") if ln not in hidden)
    page["source"], page["unchecked"] = args.source, unchecked
    if len(page["text"]) < 200:
        page["unchecked"].append("Under 200 characters of text found: the page may need JavaScript or be blocked")
    (out / "page.json").write_text(json.dumps(page, indent=2, ensure_ascii=False), encoding="utf-8")
    for item in page["dead_links"]:
        print(f"[WARN] link goes nowhere: {item}")
    for item in page["form_issues"]:
        print(f"[WARN] {item}")
    for item in page["hidden_text"]:
        print(f"[WARN] text visitors cannot see: \"{item[:160]}\"")
    print(f"{len(page['headings'])} headings, {len(page['actions'])} buttons, {len(page['fields'])} form fields, {len(page['text'].split())} words")
    for item in page["unchecked"]:
        print(f"[UNCHECKED] {item}")


if __name__ == "__main__":
    main()
