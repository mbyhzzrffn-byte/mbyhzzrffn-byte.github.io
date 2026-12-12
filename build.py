#!/usr/bin/env python3
"""Build static pages for 單位價格實驗室 · @hgr7371.

Usage:
  python3 build.py            # render every data/<slug>.json -> <slug>/index.html, plus hub index.html
  python3 build.py fishoil    # render only data/fishoil.json -> fishoil/index.html, plus hub

To change links/prices: edit data/<slug>.json, then run
  python3 build.py && git add -A && git commit -m "update" && git push
The official product page is kept in "official_url" for reference.
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SITE_NAME = "單位價格實驗室 · @hgr7371"
e = html.escape

CSS = """
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#f6f7f8;color:#1f2328;font-family:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei","Helvetica Neue",Arial,sans-serif;line-height:1.5}
.wrap{max-width:640px;margin:0 auto;padding:14px 14px 32px}
.nav{font-size:14px;margin:2px 0 12px}
.nav a{color:#57606a;text-decoration:none}
header.top h1{font-size:24px;line-height:1.3;margin:6px 0 6px;font-weight:800;letter-spacing:.2px}
.sub{font-size:13px;color:#57606a;margin:0 0 6px}
.hint{font-size:13px;color:#57606a;margin:0 0 14px}
.brand{font-size:13px;color:#8b949e;text-align:right;margin-top:22px}
section.group{background:#fff;border-radius:14px;padding:12px 12px 4px;margin:0 0 16px;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.group h2{font-size:17px;margin:0 0 10px;padding:6px 10px;border-radius:8px;font-weight:800}
.teal h2{color:#0f8f84;background:#e6f6f4}
.amber h2{color:#d97706;background:#fff7e6}
.card{border-top:1px solid #eef0f2;padding:12px 2px 14px}
.card:first-of-type{border-top:0}
.row{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
.name{font-size:16px;font-weight:700;margin:0}
.rank{display:inline-block;min-width:22px;height:22px;line-height:22px;text-align:center;border-radius:11px;font-size:12px;color:#fff;margin-right:6px;vertical-align:1px}
.teal .rank{background:#14a89b}
.amber .rank{background:#e98a12}
.total{font-size:13px;color:#57606a;white-space:nowrap;padding-top:3px}
.unit{font-size:22px;font-weight:800;margin:6px 0 2px}
.teal .unit{color:#0f8f84}
.amber .unit{color:#d97706}
.spec{font-size:13px;color:#57606a;margin:0 0 8px}
.badge{display:inline-block;font-size:12px;color:#1a7f37;background:#eaf6ec;border:1px solid #cde9d3;border-radius:999px;padding:1px 8px;margin:0 0 10px}
.btn{display:block;text-align:center;text-decoration:none;font-size:16px;font-weight:700;color:#fff;background:#ee4d2d;border-radius:10px;padding:11px 12px}
.btn:active{opacity:.85}
footer.note{font-size:12.5px;color:#57606a;background:#fff;border-radius:10px;padding:10px 12px;margin-top:6px}
.issues{list-style:none;padding:0;margin:10px 0}
.issues li{margin:0 0 10px}
.issues a{display:block;background:#fff;border-radius:12px;padding:14px;text-decoration:none;color:#1f2328;font-weight:700;font-size:16px;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.issues a span{display:block;font-weight:400;font-size:13px;color:#57606a;margin-top:3px}
"""


def page(title, body, desc=""):
    return (
        "<!doctype html>\n<html lang=\"zh-Hant\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
        f"<title>{e(title)}</title>\n"
        f"<meta name=\"description\" content=\"{e(desc or title)}\">\n"
        f"<style>{CSS}</style>\n</head>\n<body>\n<div class=\"wrap\">\n{body}\n</div>\n</body>\n</html>\n"
    )


def fmt_price(n):
    return f"NT${n:,.0f}"


def render_issue(slug):
    d = json.loads((DATA / f"{slug}.json").read_text(encoding="utf-8"))
    parts = [
        '<div class="nav"><a href="../">← 全部期數總索引</a></div>',
        '<header class="top">',
        f"<h1>{e(d['title'])}</h1>",
        f"<p class=\"sub\">{e(d['subtitle'])}</p>",
        '<p class="hint">◀ 單位價越低＝同樣 1000mg 越便宜</p>',
        "</header>",
    ]
    for g in d["groups"]:
        items = sorted((p for p in d["products"] if p["group"] == g["id"]), key=lambda p: p["rank"])
        if not items:
            continue
        parts.append(f'<section class="group {e(g.get("color", "teal"))}">')
        parts.append(f"<h2>{e(g['title'])}</h2>")
        for p in items:
            parts.append('<article class="card">')
            parts.append('<div class="row">')
            parts.append(f'<p class="name"><span class="rank">{int(p["rank"])}</span>{e(p["name"])}</p>')
            parts.append(f'<div class="total">總價 {fmt_price(p["price"])}</div>')
            parts.append("</div>")
            parts.append(f'<div class="unit">NT${p["unit_price_per_1000mg"]:.2f} / 1000mg</div>')
            if p.get("spec_note"):
                parts.append(f'<p class="spec">{e(p["spec_note"])}</p>')
            parts.append(f'<div class="badge">✅ {e(p["store"])}</div>')
            parts.append(
                f'<a class="btn" href="{e(p["url"], quote=True)}" target="_blank" rel="noopener noreferrer">前往官方旗艦賣場 →</a>'
            )
            parts.append("</article>")
        parts.append("</section>")
    parts.append(f'<footer class="note">{e(d["footer_note"])}</footer>')
    parts.append('<div class="nav" style="margin-top:14px"><a href="../">← 全部期數總索引</a></div>')
    parts.append(f'<div class="brand">{e(SITE_NAME)}</div>')
    out = ROOT / slug
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page(f"{d['title']}｜{SITE_NAME}", "\n".join(parts), d["subtitle"]), encoding="utf-8")
    return d


def render_hub():
    issues = []
    for f in DATA.glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        issues.append((int(d.get("issue", 0)), f.stem, d))
    issues.sort(key=lambda x: -x[0])
    lis = []
    for num, slug, d in issues:
        if not (ROOT / slug / "index.html").exists():
            continue
        lis.append(
            f'<li><a href="./{e(slug)}/">第 {num} 期｜{e(d["title"])}<span>查核日期 {e(d.get("checked_date", ""))}・{len(d["products"])} 款</span></a></li>'
        )
    body = "\n".join([
        '<header class="top">',
        f"<h1>{e(SITE_NAME)}</h1>",
        '<p class="sub">每期一個品類，用同一把尺比「每單位實算價」。點進各期查看品項與查核賣場。</p>',
        "</header>",
        '<ul class="issues">',
        *lis,
        "</ul>",
        '<div class="brand">幫你爬完文了</div>',
    ])
    (ROOT / "index.html").write_text(page(SITE_NAME, body, "單位價格實驗室：各期品項實算比較與查核賣場"), encoding="utf-8")


def main():
    slugs = sys.argv[1:] or sorted(f.stem for f in DATA.glob("*.json"))
    for s in slugs:
        render_issue(s)
        print(f"built {s}/index.html")
    render_hub()
    (ROOT / ".nojekyll").touch()
    print("built index.html")


if __name__ == "__main__":
    main()
