#!/usr/bin/env python3
"""Open the rebuilt site in a real browser and try to break it. Needs Playwright.

  python3 check_build.py site/index.html --out run/built

Checks: script errors, sideways scroll at six widths, content with JavaScript off, content and stillness with reduced
motion, layout shift, names on every control, keyboard control of sliders and tabs, blocks left invisible after scrolling,
long-running motion with no pause button, page weight. Writes build.json and screenshots.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
import json
import re
from pathlib import Path

from _lib import FAIL, PASS, UNCHECKED, WARN, finish, result

WIDTHS = [320, 390, 768, 1024, 1440, 1920]
HIDDEN = """() => { const out = []; for (const e of document.querySelectorAll('h1,h2,h3,p,li,summary,label,button,a')) {
  if (!e.innerText?.trim() || e.closest('details:not([open])') && e.tagName !== 'SUMMARY' || e.closest('[hidden],[aria-hidden=true],[inert]')) continue;
  if (!e.getClientRects().length) continue; let o = 1; for (let n = e; n; n = n.parentElement) o *= +getComputedStyle(n).opacity;
  if (o < .5) out.push(e.innerText.trim().slice(0, 60)); } return out; }"""
BLOCKS = """() => { const out = [], T = 'h1,h2,h3,h4,p,li,dt,dd,summary,label,legend,button,a,td,th,figcaption,output,text';
  const inside = e => [...e.querySelectorAll('[data-claim]')].map(n => n.dataset.claim).join(' ');
  const near = (e, a) => { const n = e.closest('[' + a + ']'); return n ? n.getAttribute(a) : ''; };
  for (const e of document.body.querySelectorAll(T)) { if (e.closest('[aria-hidden=true],[hidden],script,style') || e.querySelector(T)) continue;
    const t = e.textContent.replace(/\\s+/g, ' ').trim(); if (!t || (!e.getClientRects().length && !e.closest('details'))) continue;
    out.push({text: t, claims: (near(e, 'data-claim') + ' ' + inside(e)).split(/[ ,]+/).filter(Boolean), ui: near(e, 'data-ui'), quote: !!e.closest('blockquote') && !e.closest('footer,cite,figcaption')}); }
  return out; }"""
NAMES = """() => [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=tab],[role=slider]')].filter(e => e.getClientRects().length)
  .filter(e => !(e.innerText?.trim() || e.textContent.trim() || e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.labels?.length || e.title)).map(e => e.outerHTML.slice(0, 90))"""


def open_page(browser, url, width=1440, height=900, **ctx):
    c = browser.new_context(viewport={"width": width, "height": height}, **ctx)
    page = c.new_page()
    page.errors = []
    page.on("pageerror", lambda e: page.errors.append(str(e).splitlines()[0]))
    page.goto(url, wait_until="load", timeout=45000)
    page.wait_for_timeout(500)
    return page


def scroll_through(page):
    height = page.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y < height:
        page.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})")
        page.wait_for_timeout(110)
        y += 450
    page.wait_for_timeout(900)


def examine(source, out):
    from playwright.sync_api import sync_playwright
    url = source if re.match(r"https?://", source) else Path(source).resolve().as_uri()
    d = {"source": source, "overflow": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            for w in WIDTHS:
                pg = open_page(b, url, w, 844 if w < 800 else 900)
                d["overflow"][w] = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
                if w in (390, 1440):
                    pg.screenshot(path=str(out / f"fold-{w}.png"))
                pg.context.close()
            pg = open_page(b, url)
            pg.evaluate("() => { window.__cls = 0; new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) __cls += e.value })).observe({type: 'layout-shift', buffered: true}); }")
            scroll_through(pg)
            d["cls"] = round(pg.evaluate("window.__cls"), 3)
            d["invisible_after_scroll"] = pg.evaluate(HIDDEN)
            d["blocks"] = pg.evaluate(BLOCKS)
            d["unnamed"] = pg.evaluate(NAMES)
            d["upgrades"] = pg.evaluate("[...new Set([...document.querySelectorAll('[data-upgrade]')].flatMap(e => e.dataset.upgrade.split(/[ ,]+/)))]")
            d["counts"] = pg.evaluate("({ranges: document.querySelectorAll('input[type=range],[role=slider]').length, tabs: document.querySelectorAll('[role=tab]').length, details: document.querySelectorAll('details').length, forms: document.forms.length, buttons: document.querySelectorAll('button').length})")
            words = set(re.findall(r"[a-z']{4,}", pg.evaluate("[...document.querySelectorAll('h1,h2,h3,p,summary,legend,label')].filter(e => e.getClientRects().length && !e.closest('[hidden]') && (!e.closest('details:not([open])') || e.tagName === 'SUMMARY')).map(e => e.textContent).join(' ')").lower()))
            dead = []
            for i in range(d["counts"]["ranges"]):
                h = pg.locator("input[type=range],[role=slider]").nth(i)
                if not h.is_visible():
                    continue
                label = pg.evaluate("e => e.labels?.[0]?.innerText || e.getAttribute('aria-label') || e.id", h.element_handle())
                read = "e => (e.value ?? '') + '|' + (e.getAttribute('aria-valuenow') ?? '')"
                h.focus()
                was = h.evaluate(read)
                body = pg.evaluate("document.body.innerText")
                for _ in range(4):
                    pg.keyboard.press("ArrowRight")
                if h.evaluate(read) == was:  # may already be at its end
                    for _ in range(4):
                        pg.keyboard.press("ArrowLeft")
                pg.wait_for_timeout(500)
                if h.evaluate(read) == was:
                    dead.append(f"slider '{label}' does not move with arrow keys")
                elif pg.evaluate("document.body.innerText") == body:
                    dead.append(f"slider '{label}' moves but no words change, so a screen reader hears nothing")
            tabs = pg.locator("[role=tab]")
            if tabs.count() > 1:
                tabs.nth(0).focus()
                pg.keyboard.press("ArrowRight")
                if tabs.nth(1).get_attribute("aria-selected") != "true":
                    dead.append("tabs do not move with arrow keys")
            d["dead_controls"] = dead
            # Words written by a script only show once someone uses the page, so use it and read again.
            known = {x["text"] for x in d["blocks"]}
            d["after_use"] = 0
            def read_again():
                for x in pg.evaluate(BLOCKS):
                    if x["text"] not in known:
                        known.add(x["text"])
                        d["blocks"].append(x)
                        d["after_use"] += 1
            read_again()
            buttons = pg.locator("main button:not([type=submit]):visible, main summary:visible, main [role=tab]:visible")
            for i in range(min(buttons.count(), 40)):
                try:
                    buttons.nth(i).click(timeout=400)
                    pg.wait_for_timeout(120)
                    read_again()
                except Exception:  # Covered or gone after an earlier click. Nothing to read.
                    continue
            d["errors"] = pg.errors
            pg.context.close()
            pg = open_page(b, url, java_script_enabled=False)
            seen = set(re.findall(r"[a-z']{4,}", pg.locator("body").inner_text().lower()))
            d["without_js"] = round(len(words & seen) / max(1, len(words)), 2)
            pg.screenshot(path=str(out / "no-js.png"))
            pg.context.close()
            pg = open_page(b, url, reduced_motion="reduce")
            scroll_through(pg)
            d["reduced_hidden"] = pg.evaluate(HIDDEN)
            pg.evaluate("window.scrollTo(0,0)")
            pg.wait_for_timeout(400)
            one = pg.screenshot()
            pg.wait_for_timeout(700)
            d["reduced_still"] = pg.screenshot() == one
            pg.context.close()
            pg = open_page(b, url)
            pg.wait_for_timeout(6000)
            one = pg.screenshot()
            pg.wait_for_timeout(500)
            d["moves_after_6s"] = pg.screenshot() != one
            d["has_pause"] = pg.evaluate("[...document.querySelectorAll('button')].some(b => /pause|play|stop/i.test((b.innerText || '') + (b.getAttribute('aria-label') || '')))")
            d["weight_kb"] = round(pg.evaluate("(performance.getEntriesByType('resource').reduce((n, r) => n + (r.decodedBodySize || 0), 0) + document.documentElement.outerHTML.length) / 1024"))
            pg.context.close()
        finally:
            b.close()
    return d


def judge(d):
    out = []
    wide = {w: n for w, n in d["overflow"].items() if n > 0}
    rows = [
        ("script errors", d["errors"], "none"),
        ("sideways scroll", [f"{n}px at {w}px wide" for w, n in wide.items()], f"none from {WIDTHS[0]} to {WIDTHS[-1]}px"),
        ("left invisible", d["invisible_after_scroll"], "every block appears once reached"),
        ("control names", d["unnamed"], "every control has a name"),
        ("keyboard control", d["dead_controls"], f"{d['counts']['ranges']} sliders and {d['counts']['tabs']} tabs work by keyboard and say what changed"),
        ("reduced motion hides nothing", d["reduced_hidden"], "all content still shown"),
    ]
    for name, bad, good in rows:
        out.append(result(name, FAIL if bad else PASS, f"{len(bad)} found" if bad else good, bad))
    out.append(result("reduced motion is still", PASS if d["reduced_still"] else FAIL, "nothing moves by itself" if d["reduced_still"] else "the first screen still moves"))
    js = d["without_js"]
    out.append(result("without JavaScript", PASS if js >= .85 else FAIL, f"{js:.0%} of the wording is still readable"))
    out.append(result("layout shift", PASS if d["cls"] <= .1 else FAIL, f"{d['cls']} while scrolling (limit 0.1)"))
    if d["moves_after_6s"] and not d["has_pause"]:
        out.append(result("endless motion", WARN, "the first screen is still moving after 6 seconds and there is no pause button; add one unless the motion is tiny"))
    c = d["counts"]
    if not (c["ranges"] or c["tabs"] or c["details"]):
        out.append(result("something to do", WARN, "the page has nothing for a visitor to try"))
    out.append(result("page weight", PASS if d["weight_kb"] <= 1500 else WARN, f"{d['weight_kb']}KB unpacked"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        d = examine(a.source, out)
    except ImportError:
        finish([result("built site", UNCHECKED, "Playwright is not installed, so the build was not opened in a browser")], a.json)
    (out / "build.json").write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    finish(judge(d), a.json)


if __name__ == "__main__":
    main()
