#!/usr/bin/env python3
"""
Detour 365 – Blog generator
- Reads published Markdown files from content/posts/
- Auto-matches missing youtube_id by date (within 6 days) using d365_yt_embeds.json
- Creates simple cards from embeds for videos without Markdown
- Builds data/blog.json + blog.html + individual post pages
"""

import json
import re
import frontmatter
import markdown

from datetime import datetime, timedelta
from pathlib import Path

from blog_colors import get_dark_palette_color, FALLBACK_TEAL

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "content" / "posts"
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "posts"
BLOG_HTML = ROOT / "blog.html"
BLOG_JSON = DATA_DIR / "blog.json"
EMBEDS_JSON = DATA_DIR / "d365_yt_embeds.json"
PODCASTS_JSON = DATA_DIR / "podcast.json"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")

def youtube_thumbnail(youtube_id: str) -> str:
    return f"https://i.ytimg.com/vi/{youtube_id}/hqdefault.jpg" if youtube_id else ""

def get_thumbnail(post: dict) -> str:
    if post.get("image_url"):
        return post["image_url"]
    if post.get("youtube_id"):
        return youtube_thumbnail(post["youtube_id"])
    if post.get("thumbnail"):
        return post["thumbnail"]
    return "/images/detour365-logo-square.jpeg"

def parse_date(date_str: str):
    """Return a date object or None."""
    if not date_str:
        return None
    try:
        return datetime.strptime(str(date_str)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None

def extract_youtube_id(embed_src: str) -> str:
    """Pull the video ID from an embed URL like https://www.youtube.com/embed/VIDEO_ID"""
    if not embed_src:
        return ""
    match = re.search(r"/embed/([a-zA-Z0-9_-]{11})", embed_src)
    return match.group(1) if match else ""

def load_markdown_posts() -> list[dict]:
    posts = []
    if not POSTS_DIR.exists():
        return posts

    for md_path in sorted(POSTS_DIR.glob("*.md")):
        post = frontmatter.load(md_path)
        meta = post.metadata

        if meta.get("status", "draft") != "published":
            continue

        slug = meta.get("slug") or slugify(meta.get("title", md_path.stem))
        html_body = markdown.markdown(
            post.content,
            extensions=["extra", "nl2br", "sane_lists"]
        )

        entry = {
            "source": "markdown",
            "slug": slug,
            "filename": md_path.name,
            "type": meta.get("type", "text"),
            "title": meta.get("title", "Untitled"),
            "date": meta.get("date", ""),
            "episode": meta.get("episode"),
            "passage": meta.get("passage", ""),
            "series": meta.get("series", ""),
            "categories": meta.get("categories", []),
            "tags": meta.get("tags", []),
            "description": meta.get("description", ""),
            "excerpt": meta.get("excerpt") or (meta.get("description") or "")[:220],
            "youtube_id": meta.get("youtube_id", ""),
            "youtube_url": meta.get("youtube_url", ""),
            "spotify_url": meta.get("spotify_url", ""),
            "image_url": meta.get("image_url", ""),
            "resources": meta.get("resources", []),
            "featured": meta.get("featured", False),
            "html_body": html_body,
        }

        entry["thumbnail"] = get_thumbnail(entry)
        entry["card_bg"] = get_dark_palette_color(entry["thumbnail"])
        posts.append(entry)

    return posts

def load_youtube_videos() -> list[dict]:
    if not EMBEDS_JSON.exists():
        print(f"Warning: {EMBEDS_JSON} not found")
        return []

    data = json.loads(EMBEDS_JSON.read_text())
    videos = []

    for item in data:
        yt_id = extract_youtube_id(item.get("embed_src", ""))
        if not yt_id:
            continue

        date_str = (item.get("date_uploaded") or "")[:10]

        videos.append({
            "source": "youtube",
            "slug": slugify(item.get("title", "untitled")),
            "type": "video",
            "title": item.get("title", "Untitled"),
            "date": date_str,
            "description": None,
            "excerpt": "",
            "youtube_id": yt_id,
            "youtube_url": f"https://www.youtube.com/watch?v={yt_id}",
            "thumbnail": youtube_thumbnail(yt_id),
            "card_bg": get_dark_palette_color(youtube_thumbnail(yt_id)),
            "featured": False,
            "html_body": "<p>Video embed available.</p>",
        })

    return videos

def load_old_podcasts() -> list[dict]:
    if not PODCASTS_JSON.exists():
            print(f"Warning: {PODCASTS_JSON} not found")
            return []
    
    data = json.loads(PODCASTS_JSON.read_text())
    old_podcasts = []
    cutoff_date = datetime(2024, 4, 30)

    for item in data:
        original_date = item.get("date") or ""
        if not original_date:
            continue
        
        # Parse the "YYYY Month DD" string into a datetime object
        parsed_date = datetime.strptime(original_date, "%Y %B %d")
        
        # Compare as datetime objects (matches YYYY-MM-DD chronological order)
        if parsed_date < cutoff_date:
            old_podcasts.append({
                        "source": "spotify",
                        "slug": slugify(item.get("title", "untitled")),
                        "type": "audio",
                        "title": item.get("title", "Untitled"),
                        "date": parsed_date.strftime("%Y-%m-%d"),
                        "description": item.get("passage"),
                        "excerpt": "",
                        "youtube_id": "",
                        "youtube_url": item.get("spotify_link"),
                        "thumbnail": "https://detour365.org/images/detour365-logo-square.jpeg",
                        "card_bg": get_dark_palette_color("https://detour365.org/images/detour365-logo-square.jpeg"),
                        "featured": False,
                        "html_body": "<p>Audio embed available.</p>",
                    })
        
    return old_podcasts


def enrich_markdown_with_youtube(md_posts: list[dict], yt_videos: list[dict]) -> list[dict]:
    """
    If a Markdown post is missing youtube_id, try to match it to a YouTube video
    published within 6 days after the Markdown date.
    """
    yt_with_dates = []
    for v in yt_videos:
        d = parse_date(v.get("date"))
        if d:
            yt_with_dates.append((d, v))

    for post in md_posts:
        if post.get("youtube_id"):
            continue

        post_date = parse_date(post.get("date"))
        if not post_date:
            continue

        window_end = post_date + timedelta(days=6)
        candidates = [
            v for d, v in yt_with_dates
            if post_date <= d <= window_end
        ]

        if len(candidates) == 1:
            match = candidates[0]
            post["youtube_id"] = match["youtube_id"]
            post["youtube_url"] = match["youtube_url"]
            post["thumbnail"] = match["thumbnail"]
            post["card_bg"] = get_dark_palette_color(match["thumbnail"]) 
            print(f"  ✓ Auto-matched '{post['title']}' → {match['youtube_id']}")
        elif len(candidates) > 1:
            print(f"  ! Multiple YouTube matches for '{post['title']}' ({post_date}) – skipping auto-match")

    return md_posts

def merge_posts(md_posts: list[dict], yt_videos: list[dict], old_podcasts: list[dict]) -> list[dict]:
    """Prefer Markdown version when a youtube_id already exists."""
    md_posts = enrich_markdown_with_youtube(md_posts, yt_videos)

    used_ids = {p["youtube_id"] for p in md_posts if p.get("youtube_id")}
    combined = md_posts[:]

    for v in yt_videos:
        if v["youtube_id"] not in used_ids:
            combined.append(v)

    for op in old_podcasts:
            combined.append(op)

    combined.sort(key=lambda p: (not p.get("featured", False), p.get("date") or ""), reverse=True)
    return combined

def write_blog_json(posts: list[dict]):
    DATA_DIR.mkdir(exist_ok=True)
    payload = {
        "updatedAt": datetime.utcnow().isoformat() + "Z",
        "count": len(posts),
        "posts": posts,
    }
    BLOG_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    print(f"Wrote {BLOG_JSON}")

def render_card(post: dict) -> str:
    type_badge = {"podcast": "Podcast", "video": "Video", "text": "Article"}.get(post["type"], "Post")
    bg = post.get("card_bg", FALLBACK_TEAL)
    links = []

    if post.get("youtube_url"):
        links.append(f'<a href="{post["youtube_url"]}" target="_blank">Watch</a>')
    """
    --------- Use With Future Versions ----------
    if post.get("spotify_url"):
        links.append(f'<a href="{post["spotify_url"]}" target="_blank">Listen</a>')
    if post.get("source") == "markdown":
        links.append(f'<a href="posts/{post["slug"]}.html">Read notes</a>')
    else:
        links.append(f'<a href="{post.get("youtube_url", "#")}" target="_blank">Watch on YouTube</a>')
    """

    return f"""
    <article class="blog-card" style="background:{bg};">
      <img src="{post["thumbnail"]}" alt="{post["title"]}">
      <div class="card-body" style="background:{bg};">
        <span class="badge">{type_badge}</span>
        <h2>{post["title"]}</h2>
        <p class="meta">{post.get("date", "")}</p>
        <p class="excerpt">{post.get("excerpt") or ""}</p>
        <div class="links">{ " · ".join(links) }</div>
      </div>
    </article>
    """

def write_blog_html(posts: list[dict]):
    cards = "\n".join(render_card(p) for p in posts)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Blog – Detour 365</title>
  <link rel="stylesheet" href="css/styles.css">
  <link rel="stylesheet" href="css/night.css">
  <style>
    .blog-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.5rem; padding: 1rem; }}
    .blog-card {{ border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,.25); }}
    .blog-card img {{ width: 100%; height: 180px; object-fit: cover; display: block; }}
    .card-body {{ padding: 1rem; color: #e8f4f8; }}
    .badge {{ background: rgba(255,255,255,.15); color: #fff; font-size: .75rem; padding: .2rem .5rem; border-radius: 4px; }}
    .card-body h2 {{ color: #ffffff; margin: .5rem 0 .25rem; }}
    .meta {{ color: #a0c4d4; font-size: .85rem; }}
    .excerpt {{ color: #d0e6ee; font-size: .95rem; }}
    .links a {{ color: #7ec8e3; margin-right: .5rem; text-decoration: none; }}
    .links a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body class="body">
  <header class="header"><h1>Detour 365 Blog</h1></header>
  <main>
    <div class="blog-grid">
      {cards}
    </div>
  </main>
</body>
</html>
"""
    BLOG_HTML.write_text(html)
    print(f"Wrote {BLOG_HTML}")

def write_individual_posts(posts: list[dict]):
    """Only write full pages for Markdown-sourced posts."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    count = 0
    for post in posts:
        if post.get("source") != "markdown":
            continue
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{post["title"]} – Detour 365</title>
  <link rel="stylesheet" href="../css/styles.css">
</head>
<body>
  <article>
    <h1>{post["title"]}</h1>
    <p class="meta">{post["date"]}</p>
    {post["html_body"]}
  </article>
  <p><a href="../blog.html">← Back to Blog</a></p>
</body>
</html>
"""
        (OUTPUT_DIR / f"{post['slug']}.html").write_text(html)
        count += 1
    print(f"Wrote {count} individual post pages")

def main():
    md_posts = load_markdown_posts()
    yt_videos = load_youtube_videos()
    old_podcasts = load_old_podcasts()
    posts = merge_posts(md_posts, yt_videos, old_podcasts)

    print(f"Markdown posts: {len(md_posts)}")
    print(f"YouTube-only cards: {len(posts) - len(md_posts)}")
    print(f"Total cards: {len(posts)}")

    write_blog_json(posts)
    write_blog_html(posts)
    write_individual_posts(posts)

if __name__ == "__main__":
    main()