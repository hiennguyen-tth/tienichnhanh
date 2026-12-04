#!/usr/bin/env python3
"""Static site builder for Tiện Ích Nhanh.

Each page lives in src/pages/<slug>.html and starts with a JSON header inside
an HTML comment:

<!--{"title": "...", "description": "...", "h1": "...", "category": "tool|game|info",
     "icon": "💰", "order": 10}-->
...page body (HTML + optional <script>)...

Run:  python3 build.py   -> writes everything into public/
To add a new tool: drop one new file into src/pages and rebuild.
"""
import datetime
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src" / "pages"
OUT = ROOT / "public"
CONFIG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
BASE = CONFIG["base_url"].rstrip("/")
PUB = CONFIG["adsense_client"]
SITE = CONFIG["site_name"]
TODAY = datetime.date.today().isoformat()

HEADER_RE = re.compile(r"^\s*<!--(\{.*?\})-->", re.S)


def load_pages():
    pages = []
    for f in sorted(SRC.glob("*.html")):
        raw = f.read_text(encoding="utf-8")
        m = HEADER_RE.match(raw)
        if not m:
            raise SystemExit(f"Missing JSON header in {f.name}")
        meta = json.loads(m.group(1))
        meta["slug"] = f.stem
        meta["body"] = raw[m.end():].strip().replace("{{EMAIL}}", CONFIG.get("contact_email", ""))
        meta.setdefault("category", "tool")
        meta.setdefault("order", 100)
        meta.setdefault("icon", "🔧")
        pages.append(meta)
    pages.sort(key=lambda p: (p["order"], p["slug"]))
    return pages


def url_for(slug):
    return f"{BASE}/" if slug == "index" else f"{BASE}/{slug}/"


def nav_html(pages):
    tools = [p for p in pages if p["category"] == "tool"]
    games = [p for p in pages if p["category"] == "game"]
    links = "".join(f'<a href="/{p["slug"]}/">{p["icon"]} {html.escape(p["short"] if "short" in p else p["h1"])}</a>' for p in tools + games)
    return links


def page_html(p, pages):
    title = p["title"]
    desc = p["description"]
    canonical = url_for(p["slug"])
    related = [q for q in pages if q["category"] in ("tool", "game") and q["slug"] != p["slug"]][:6]
    related_html = ""
    if p["category"] in ("tool", "game") and related:
        cards = "".join(
            f'<a class="card" href="/{q["slug"]}/"><span class="ic">{q["icon"]}</span><b>{html.escape(q["h1"])}</b></a>'
            for q in related
        )
        related_html = f'<section class="related"><h2>Công cụ khác</h2><div class="grid">{cards}</div></section>'
    ld = {
        "@context": "https://schema.org",
        "@type": "WebApplication" if p["category"] in ("tool", "game") else "WebPage",
        "name": p["h1"],
        "url": canonical,
        "description": desc,
        "inLanguage": "vi",
    }
    if p["category"] in ("tool", "game"):
        ld["applicationCategory"] = "GameApplication" if p["category"] == "game" else "UtilitiesApplication"
        ld["operatingSystem"] = "Any"
        ld["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "VND"}
    faq_ld = ""
    if p.get("faq"):
        faq = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in p["faq"]
            ],
        }
        faq_ld = f'<script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>'
        faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in p["faq"])
        faq_block = f'<section class="faq"><h2>Câu hỏi thường gặp</h2>{faq_html}</section>'
    else:
        faq_block = ""
    updated = p.get("updated", TODAY)
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="google-adsense-account" content="{PUB}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:locale" content="vi_VN">
<meta name="theme-color" content="#0f766e">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/site.js"></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{faq_ld}
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}" crossorigin="anonymous"></script>
</head>
<body>
<header class="top">
  <div class="wrap bar">
    <a class="logo" href="/"><span>⚡</span> {SITE}</a>
    <button class="menu-btn" aria-label="Mở menu" onclick="document.body.classList.toggle('nav-open')">☰</button>
  </div>
  <nav class="wrap nav">{nav_html(pages)}</nav>
</header>
<main class="wrap">
{'' if p['slug'] == 'index' else f'<p class="crumb"><a href="/">Trang chủ</a> › {html.escape(p["h1"])}</p>'}
<h1>{html.escape(p['h1'])}</h1>
{p['body']}
{faq_block}
{related_html}
</main>
<footer class="foot">
  <div class="wrap">
    <p><b>{SITE}</b> — công cụ tính toán và trò chơi miễn phí, chạy ngay trên trình duyệt, không cần đăng ký.</p>
    <p><a href="/gioi-thieu/">Giới thiệu</a> · <a href="/lien-he/">Liên hệ</a> · <a href="/chinh-sach-bao-mat/">Chính sách bảo mật</a> · <a href="/dieu-khoan/">Điều khoản</a></p>
    <p class="muted">Cập nhật: {updated}. Kết quả chỉ mang tính tham khảo.</p>
  </div>
</footer>
</body>
</html>
"""


def build_index(pages):
    tools = [p for p in pages if p["category"] == "tool"]
    games = [p for p in pages if p["category"] == "game"]

    def cards(items):
        return "".join(
            f'<a class="card big" href="/{p["slug"]}/"><span class="ic">{p["icon"]}</span><b>{html.escape(p["h1"])}</b><small>{html.escape(p["description"][:110])}</small></a>'
            for p in items
        )

    body = f"""<p class="lead">Bộ công cụ tính toán cho người Việt — tính lương, lãi vay, lịch âm, sức khỏe — cùng các trò chơi trí tuệ mỗi ngày. Miễn phí, nhanh, không cần cài đặt.</p>
<h2>🧮 Công cụ tính toán</h2>
<div class="grid">{cards(tools)}</div>
<h2>🎮 Trò chơi trí tuệ</h2>
<div class="grid">{cards(games)}</div>"""
    return {
        "slug": "index",
        "title": f"{SITE} — Tính lương Gross Net, lãi vay, lịch âm & game trí tuệ 2026",
        "description": "Công cụ miễn phí: tính lương Gross sang Net 2026, tính lãi vay ngân hàng, đổi lịch âm dương, tính lãi tiết kiệm, BMI và game Sudoku, 2048 mỗi ngày.",
        "h1": f"{SITE} — Công cụ & trò chơi miễn phí",
        "category": "info",
        "body": body,
    }


def main():
    pages = load_pages()
    index = build_index(pages)
    for p in pages + [index]:
        target = OUT / "index.html" if p["slug"] == "index" else OUT / p["slug"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page_html(p, pages), encoding="utf-8")
    urls = [url_for("index")] + [url_for(p["slug"]) for p in pages]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
    sitemap += "</urlset>\n"
    (OUT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (OUT / "ads.txt").write_text(f"google.com, {PUB.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    print(f"Built {len(pages) + 1} pages -> {OUT}")


if __name__ == "__main__":
    main()
