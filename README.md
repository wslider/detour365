# Detour 365

[![Live Site](https://img.shields.io/badge/Live%20Site-detour365.org-blue)](https://detour365.org/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-wslider.github.io-green)](https://wslider.github.io/detour365/)

Static website and supporting tooling for the **Detour 365** Bible study project and podcast.  
The site serves weekly studies, episode archives, verse of the day, prayer requests, statistics, and related content.

![Detour 365](https://raw.githubusercontent.com/wslider/detour365/main/images/hurricane-ridge-olymipic.jpg)

**Live site:** [detour365.org](https://detour365.org/)  
**GitHub Pages:** [wslider.github.io/detour365](https://wslider.github.io/detour365/)

## Features

| Feature | Description | Key Files |
|---------|-------------|-----------|
| **Home** | Proverbs 3:5–6, latest episode, verse of the day, current week’s study | `index.html`, `js/thisWeek.js`, `js/youtube.js` |
| **Verse of the Day** | Daily verse with shareable image generation (html2canvas + Web Share API) | `js/daily.js`, `data/daily.json` |
| **Episode Archive** | Searchable/filterable archive driven by JSON | `archives.html`, `js/archives.js`, `data/podcast.json` |
| **Statistics** | Charts for books, literary types, episode counts, and word cloud | `stats.html`, `python/stats.py`, `plots/` |
| **Prayer Requests** | Add / view prayer requests (HTMX + Cloudflare Functions API) | `prayer.html`, `functions/api/` |
| **About** | Ministry timeline (Detour 239 → Detour 365) | `about.html` |
| **Newsletter & Blog** | Supporting pages for updates | `newsletter.html`, `blog.html` |
| **YouTube Integration** | Latest video embed via RSS-to-JSON; embed generation scripts | `js/youtube.js`, `python/youtube_embeds.py` |
| **Content Pipeline** | JSON/CSV driven content + Python generation for charts and automation | `data/`, `python/` |

### Tech Stack

- **Frontend**: Plain HTML, CSS, vanilla JavaScript (ES modules)
- **Interactivity**: HTMX (prayer page), html2canvas (verse share images)
- **Backend / Edge**: Cloudflare Workers Static Assets + Functions (`wrangler.jsonc`, `functions/api/`)
- **Data**: JSON (`podcast.json`, `daily.json`) and CSV (`bible_books.csv`)
- **Analytics & Charts**: Python (pandas, matplotlib, seaborn, wordcloud) → static images in `plots/`
- **Hosting**: Cloudflare Workers Static Assets (primary at detour365.org) + GitHub Pages
- **Automation**: Python scripts for stats, YouTube embeds, newsletter subscriber queries (D1)

## Repository Structure

```
detour365/
├── index.html, about.html, archives.html, stats.html, prayer.html, ...
├── css/
├── js/                  # daily.js, youtube.js, archives.js, thisWeek.js, ...
├── data/                # podcast.json, daily.json, bible_books.csv
├── images/
├── plots/               # generated charts (book_counts, category_counts, wordcloud, etc.)
├── python/              # stats.py, youtube_embeds.py, auto_email_list.py, ...
├── functions/api/       # Cloudflare Functions (prayer requests, etc.)
├── wrangler.jsonc
└── requirements.txt
```

## Local Development

No build step required for the static site.

```bash
# Preview the site
python3 -m http.server 8080
# → http://localhost:8080
```

For Python tooling (charts, etc.):

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python python/stats.py
```

## Updating Content

1. **Episodes** — Edit `data/podcast.json`
2. **Verse of the day** — Update `data/daily.json`
3. **Charts** — Run `python python/stats.py` and commit the updated files in `plots/`
4. **Prayer / other API-backed features** — Handled via Cloudflare Functions + D1

## Deployment

```bash
npx wrangler deploy
```

Primary hosting is Cloudflare Workers Static Assets at **detour365.org**.  
GitHub Pages also serves the static assets from `main`. Prefer the canonical domain (`https://detour365.org/`) in meta tags and asset paths.

## Possible Future Features

- Improved verse-of-the-day image generation (true canvas drawing, multiple aspect ratios, preview, optional backgrounds from `daily.json`)
- Cookieless Cloudflare Web Analytics with aggregated traffic data surfaced on the Stats page
- Richer prayer request features (moderation, notifications, archival)
- Automated newsletter generation and sending (building on existing D1 subscriber queries)
- Search across episodes and studies
- Mobile-optimized sharing and offline support
- Additional study series tooling and series landing pages

## Contributing

This is a personal ministry project. Useful contributions include:

- Content corrections or episode metadata improvements
- Accessibility and responsive design fixes
- Verse card / share image improvements
- Documentation or small tooling enhancements

1. Branch from `main`
2. Keep the public site static and dependency-light where possible
3. Do not commit secrets, API tokens, or analytics credentials

## License & Copyright

Site content © William Slider.  
Scripture quotations follow the translations used in the episodes (NIV / ESV / WEB as credited).

---

> Trust in the Lord with all your heart  
> and lean not on your own understanding;  
> in all your ways submit to him,  
> and he will make your paths straight.  
> — Proverbs 3:5–6 (NIV)
