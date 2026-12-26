#!/usr/bin/env python3
"""Read a site's brand and its age from the rendered page. Needs Playwright.

  python3 extract_brand.py <url-or-file> --out run/work/brand.json

brand.json holds: colours by how much they are used and what for, fonts, type sizes, corner radii, logo candidates,
sample wording, and "dated" signals (fixed width, table layout, bevels, tiny text, no phone layout and so on).
It measures. Deciding which colours ARE the brand is your job: see references/brand-direction.md.
"""
import argparse
import json
import re
from pathlib import Path

JS = r"""
() => {
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const pen = Object.assign(document.createElement('canvas'), {width: 1, height: 1}).getContext('2d', {willReadFrequently: true});
  const nums = c => { if (/^rgba?\(/.test(c)) return c.match(/[\d.]+/g).map(Number); pen.clearRect(0, 0, 1, 1); pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); const d = pen.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const hex = c => { const m = nums(c); return m[3] === 0 ? null : '#' + m.slice(0,3).map(x => Math.round(x).toString(16).padStart(2,'0')).join(''); };
  const col = {}, add = (c, role, n) => { if (!c) return; const k = col[c] ??= {hex: c, area: 0, text: 0, action: 0, gradient: 0}; k[role] += n; };
  const fonts = {}, sizes = {}, radii = {}, W = innerWidth, H = document.documentElement.scrollHeight, all = [...document.body.querySelectorAll('*'), document.body].filter(vis);
  let bevel = 0, tshadow = 0, small = 0, chars = 0, centred = 0;
  for (const e of all) {
    const s = getComputedStyle(e), r = e.getBoundingClientRect(), own = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join('');
    add(hex(s.backgroundColor), 'area', r.width * r.height / (W * H));
    const act = e.matches('a,button,input[type=submit],[role=button]') && (s.backgroundImage !== 'none' || hex(s.backgroundColor));
    if (s.backgroundImage.includes('gradient')) { const st = (s.backgroundImage.match(/rgba?\([^)]+\)/g) || []); st.forEach(c => { add(hex(c), 'gradient', r.width * r.height / (W * H) / st.length); if (act) add(hex(c), 'action', 1); }); if (st.length >= 4 && r.height < 80) bevel++; }
    if (act) add(hex(s.backgroundColor), 'action', 1);
    if (own) { chars += own.length; add(hex(s.color), 'text', own.length); const f = s.fontFamily.split(',')[0].replace(/["']/g,'').trim(); fonts[f] = (fonts[f] || 0) + own.length; const z = Math.round(parseFloat(s.fontSize)); sizes[z] = (sizes[z] || 0) + own.length; if (z < 14) small += own.length; if (s.textShadow !== 'none') tshadow++; if (s.textAlign === 'center') centred += own.length; }
    const rad = Math.round(parseFloat(s.borderTopLeftRadius)); if (rad > 0 && r.height > 20) radii[rad] = (radii[rad] || 0) + 1;
  }
  const logos = [...document.querySelectorAll('header img,header svg,[class*=logo] img,[class*=logo] svg,[id*=logo] img,[id*=head] img,[id*=head] svg,img[alt*=logo i]')].filter(vis).slice(0,4)
    .map(e => { const r = e.getBoundingClientRect(); return {kind: e.tagName.toLowerCase(), src: e.currentSrc || '', x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), svg: e.tagName.toLowerCase() === 'svg' ? e.outerHTML.slice(0,3000) : ''}; });
  const text = document.body.innerText, year = (text.match(/(?:©|\(c\)|copyright)[^\d]{0,20}(\d{4})/i) || [])[1];
  const layoutTables = [...document.querySelectorAll('table')].filter(t => !t.querySelector('th') && t.getBoundingClientRect().width > 600).length;
  return {colours: Object.values(col), fonts, sizes, radii, logos, chars,
    raw: {viewport: !!document.querySelector('meta[name=viewport]'), layoutTables, bevel, tshadow, small, centred, year: year ? +year : null, exclaim: (text.match(/!/g) || []).length,
      oldTags: document.querySelectorAll('font,center,marquee,blink').length, webSafe: /verdana|tahoma|trebuchet|comic|arial|times/i.test(Object.keys(fonts).join()),
      interactive: document.querySelectorAll('input[type=range],details,[role=tab],[role=slider],video,canvas,dialog').length, animated: document.getAnimations ? document.getAnimations().length : 0,
      ask: [...document.querySelectorAll('input:not([type=hidden]):not([type=submit]),select,textarea')].filter(vis).length,
      deadLinks: [...document.querySelectorAll('a[href="#"],a[href=""]')].length, stale: (text.match(/(?:christmas|easter|summer|news|updated)[^\d\n]{0,40}(20[01]\d|202[0-3])/i) || [])[1] || null,
      bestViewed: /best viewed|visitor counter|under construction/i.test(text), widest: Math.max(...[...document.body.children].filter(vis).map(e => Math.round(e.getBoundingClientRect().width)))}};
}
"""


def read(source):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("Playwright is not installed. Read colours, fonts and logo from screenshots instead, and record that.")
    url = source if re.match(r"https?://", source) else Path(source).resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(url, wait_until="load", timeout=45000)
            page.wait_for_timeout(1000)
            data = page.evaluate(JS)
            first = page.screenshot()
            page.wait_for_timeout(500)
            data["raw"]["moves"] = page.screenshot() != first
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(300)
            data["raw"]["phone_width"] = page.evaluate("document.documentElement.scrollWidth")
        finally:
            browser.close()
    return data


def dated(raw, chars):
    share = lambda n: round(100 * n / max(1, chars))
    signs = [
        (not raw["viewport"], "No phone layout: the viewport tag is missing"),
        (raw["phone_width"] > 420, f"Scrolls sideways on a phone ({raw['phone_width']}px wide at 390px)"),
        (raw["layoutTables"] > 0, "Laid out with tables"),
        (raw["bevel"] > 0, f"{raw['bevel']} bevelled or glossy bars and buttons"),
        (raw["tshadow"] > 2, f"Text shadows on {raw['tshadow']} elements"),
        (share(raw["small"]) > 40, f"{share(raw['small'])}% of the text is under 14px"),
        (raw["oldTags"] > 0, f"{raw['oldTags']} retired HTML tags (font, center, marquee)"),
        (raw["webSafe"], "Body text in a default system font of its era"),
        (raw["exclaim"] >= 4, f"{raw['exclaim']} exclamation marks"),
        (raw["bestViewed"], "Says 'best viewed at' or shows a visitor counter"),
        (bool(raw["year"]) and raw["year"] < 2022, f"Copyright line says {raw['year']}"),
        (raw.get("deadLinks", 0) > 1, f"{raw.get('deadLinks')} links go nowhere"),
        (bool(raw.get("stale")), f"Old notice still up, from {raw.get('stale')}"),
        (raw["interactive"] == 0, "Nothing on the page responds to the visitor"),
        (raw["animated"] == 0 and not raw["moves"], "Nothing moves"),
    ]
    return [text for hit, text in signs if hit]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    d = read(args.source)
    for c in d["colours"]:
        c.update({k: round(c[k], 3) for k in ("area", "gradient")})
    top = sorted(d["colours"], key=lambda c: -(c["area"] + c["gradient"] * 2 + c["action"] * .05 + c["text"] / max(1, d["chars"])))[:14]
    out = {"source": args.source, "colours": top,
           "fonts": sorted(({"name": k, "share": round(v / max(1, d["chars"]), 2)} for k, v in d["fonts"].items()), key=lambda f: -f["share"]),
           "type_sizes": sorted(int(k) for k in d["sizes"]), "radii": sorted(int(k) for k in d["radii"]), "logos": d["logos"],
           "dated": dated(d["raw"], d["chars"]), "raw": d["raw"]}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Colours: " + ", ".join(c["hex"] for c in top[:8]))
    print("Fonts:   " + ", ".join(f["name"] for f in out["fonts"][:4]))
    print(f"Dated signs ({len(out['dated'])}):")
    for s in out["dated"]:
        print(f"  - {s}")


if __name__ == "__main__":
    main()
