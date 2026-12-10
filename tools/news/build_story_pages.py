"""Build one static page per news story for eng40scricket.co.uk.

Run from the repo root:  python3 tools/news/build_story_pages.py [story-id ...]
With no ids it builds every non-archived story in assets/data/news.json.
For each story it writes:
  news/<id>/index.html              the story page (title, description, canonical,
                                    social preview and article text written in)
  assets/img/share/news/<id>.jpg    a 1200x630 social preview image
The article text is read from news/articles/<id>.html (the existing fragments).
"""
import html, json, os, re, sys
from datetime import date
from PIL import Image, ImageFilter, ImageEnhance

BASE = "https://eng40scricket.co.uk"
SITE = "England Over 40s Cricket"
NAVY = (5, 16, 43)  # brand navy #05102B


def esc(s):
    return html.escape(s, quote=True)


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B')} {d.year}"


def share_image(src, dest):
    """1200x630 JPEG: the whole story image, centred on a darkened, blurred copy of itself."""
    im = Image.open(src).convert("RGB")
    W, H = 1200, 630
    # background: cover-crop, blur, darken
    scale = max(W / im.width, H / im.height)
    bg = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg = Image.blend(bg, Image.new("RGB", (W, H), NAVY), 0.35)
    # foreground: contain, with a small margin
    fs = min((W - 40) / im.width, (H - 40) / im.height)
    fg = im.resize((round(im.width * fs), round(im.height * fs)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    bg.save(dest, "JPEG", quality=84, progressive=True)


def fix_paths(body):
    # fragments were written for /news/story.html, so "../x" meant "/x"; make them root-relative
    return re.sub(r'(href|src)="\.\./', r'\1="/', body)


def page(story, body):
    sid = story["id"]
    title = story["title"]
    full_title = f"{title} | {SITE}"
    desc = story.get("summary", "").strip()
    url = f"{BASE}/news/{sid}/"
    img = story.get("imageUrl") or ""
    # stories without a picture use the site's general preview image
    share = f"{BASE}/assets/img/share/news/{sid}.jpg" if img else f"{BASE}/assets/img/share/eng40s-share.jpg"
    ld = {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": title[:110],
        "description": desc,
        "datePublished": story["date"],
        "image": [share] + ([BASE + img] if img.startswith("/") else []),
        "mainEntityOfPage": url,
        "author": {"@type": "Organization", "name": SITE, "url": BASE + "/"},
        "publisher": {"@type": "Organization", "name": SITE,
                      "logo": {"@type": "ImageObject", "url": BASE + "/assets/img/eo40s_logo.png"}},
    }
    featured = (f'<div class="story-featured-image">\n'
                f'                        <img src="{esc(img)}" alt="{esc(title)}">\n'
                f'                    </div>\n                    ') if img else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(full_title)}</title>
    <meta name="description" content="{esc(desc)}">
    <link rel="canonical" href="{url}">
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="{SITE}">
    <meta property="og:locale" content="en_GB">
    <meta property="og:title" content="{esc(title)}">
    <meta property="og:description" content="{esc(desc)}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{share}">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="{esc(title) if img else 'The England Over 40s squad in team kit at the 2026 World Cup in Guyana'}">
    <meta property="article:published_time" content="{story['date']}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:site" content="@Eng40sCricket">
    <link rel="icon" href="/favicon.ico" sizes="any">
    <link rel="icon" type="image/png" sizes="32x32" href="/assets/img/icons/favicon-32.png">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    <script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
    </script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../../assets/css/main.css">
    <link rel="stylesheet" href="../../assets/css/broadcast-theme.css">
    <link rel="stylesheet" href="../../assets/css/brand-colours.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
</head>
<body>
    <div id="header-placeholder"></div>

    <main>
        <section class="news-hero">
            <div class="container">
                <h1 id="story-headline">{esc(title)}</h1>
                <p id="story-date-hero">{long_date(story['date'])}</p>
            </div>
        </section>

        <section class="section section-light">
            <div class="container">
                <article id="story-container" class="story-full">
                    {featured}<div class="story-body">
{body.strip()}
                    </div>
                </article>
                <div class="story-back-link">
                    <a href="/news/" class="btn btn-secondary"><i class="fas fa-arrow-left"></i> Back to News</a>
                </div>
            </div>
        </section>
    </main>

    <div id="footer-placeholder"></div>

    <script src="../../assets/js/main.js"></script>
    <script src="../../assets/js/news-badge.js"></script>
</body>
</html>
"""


def main(ids):
    news = json.load(open("assets/data/news.json", encoding="utf-8"))
    stories = [n for n in news if not n.get("archived")]
    if ids:
        stories = [n for n in stories if n["id"] in ids]
    for s in stories:
        sid = s["id"]
        body = fix_paths(open(f"news/articles/{sid}.html", encoding="utf-8").read())
        os.makedirs(f"news/{sid}", exist_ok=True)
        open(f"news/{sid}/index.html", "w", encoding="utf-8").write(page(s, body))
        if s.get("imageUrl"):
            share_image(s["imageUrl"].lstrip("/"), f"assets/img/share/news/{sid}.jpg")
        print("built", sid)


if __name__ == "__main__":
    main(sys.argv[1:])
