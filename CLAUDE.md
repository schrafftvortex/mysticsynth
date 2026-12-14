# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Mystic Synth is a personal static website (hand-written HTML/CSS/vanilla JS, no build step, no dependencies, no tests) served at `mysticsynth.net` via GitHub Pages (see `CNAME`). Pushing to `main` deploys it.

To preview locally, run `python3 -m http.server` from the repo root and open `http://localhost:8000`.

`_config.yml` lists repo files that GitHub Pages should not publish (currently `CLAUDE.md`).

## Rules

- This is a deliberately hand-built site: keep it plain HTML/CSS/vanilla JS. Don't introduce frameworks, libraries, package managers, or build tools. (Pillow, used by `new_chart.py`, is a local tool, not part of the site.)
- The author syncs between two Fedora machines through git, so never leave work uncommitted: commit to `main` when a change is done.
- Don't push. The author reviews changes on localhost and pushes them personally, unless they explicitly ask Claude to push.
- Blog workflow: draft in Markdown in `blog/posts/`, then publish with `new_post.py`. Chart workflow: one chart per week, added with `new_chart.py`.

## Structure

- Top-level pages (`index.html`, `about.html`, `mymusic.html`, `links.html`, `gallery.html`, `charts.html`, `blog.html`) each duplicate the same `<header>` hero + nav and `<footer>`. There are no includes/templates, so a nav or footer change must be made in every page, including the pages in `blog/`, `charts/`, and `gallery/` (which use `../` relative paths).
- In each page's nav, the link for the current section has `class="active"` (pages in `blog/`, `charts/` and `gallery/` mark Blog, Charts and Gallery). `new_post.py` and `new_chart.py` templates already do this.
- Layout is a centered fixed-width frame; the rules live in the "Layout refresh" block at the end of `css/styles.css`. The blog index (`main.blog-layout`) is a filter bar (`.blog-controls`: the category and sort radio forms, which `js/blogscripts.js` finds by form name) above the full-width archive, and `js/blogscripts.js` renders the archive as a tracklist: each post is one `.blog_feed_entry` grid row (three-digit orange number from `displaynum`, title link stretched over the whole row, date right-aligned on the title line, excerpt below), with rows split by hairlines inside one section panel. No hover grow on these rows.
- Every page's `<head>` links the favicon (`/favicon.ico`, `/assets/favicon/favicon-32.png`, `/assets/favicon/apple-touch-icon.png`, root-relative so the same tags work at any depth). The templates in `new_post.py` and `new_chart.py` include them. `assets/favicon/favicon-512.png` is the full-size source.
- Click-to-enlarge: add `data-lightbox` to any `<img>` and include `<script src="../js/lightbox.js" defer></script>` (adjust the path for top-level pages) to open it on a fit-to-window overlay; `data-caption` overrides the alt-text caption. Chart pages and the `new_chart.py` template use it; the `charts.html` listing still links each image to its chart page.
- Masthead wordmark: every page's hero `<h1>` is `<span class="wordmark-mystic">Mystic</span> <span class="wordmark-synth">Synth</span>` (blue/orange). Only `index.html` adds `<span class="wordmark-welcome">Welcome to</span>` before it, on its own small line; don't add it to other pages or the templates.
- Masthead tagline: each page's `.hero <p>` holds a default tagline for visitors without JavaScript, and `js/taglines.js` (the editable `TAGLINES` list) swaps in a random one. It's loaded with a plain `<script>` right after the hero `</div>`, not `defer`, so the swap happens before first paint. Every page and both script templates include it.
- Cache busting: every local CSS and JS file a page loads is linked with `?v=N` (`css/styles.css`, `js/taglines.js`, `js/blogscripts.js`, `js/latestposts.js`, `js/lightbox.js`, `js/posts.js`, `js/charts.js`, `js/nowlistening.js`), with a separate N for each file. Whenever one of those files changes, bump its N everywhere it's linked in the same commit (pages plus the `new_post.py` and `new_chart.py` templates), e.g. `grep -rl 'styles.css?v=3' --include=*.html --include=*.py . | xargs sed -i 's/styles\.css?v=3/styles.css?v=4/'`. A newly linked local CSS/JS file starts at `?v=1`. `new_post.py` bumps `posts.js?v=` in `index.html` and `blog.html` itself, since it rewrites `posts.js` on every post, and `new_chart.py` likewise bumps `charts.js?v=` in `index.html`. (`js/script.js` isn't loaded by any page.)
- All pages share `css/styles.css`. Links are light blue `#89CFF0` and turn orange `#FF7F00` on hover.
- Each page has its own `<title>` in the form `Page Name | Mystic Synth` (the home page is just `Mystic Synth`) and its own meta description. The footer reads `&copy; 2026 Mystic Synth` on every page.
- `gallery/` is hand-maintained: each album on `gallery.html` is a manually written block linking to a subpage and cover image. The Pictures of Me and Pictures of Schrafft albums are commented out until their pages get real content.

## Blog system

`js/posts.js` is the list of blog posts: its `page_listing` object is the single source for every post's title, link, date (`YYYY-MM-DD hh:mm AM/PM`), excerpt, and category. Two pages read it, and each loads `js/posts.js` before its own script:

- `blog.html` → `js/blogscripts.js` renders the feed into `#blog_construct_div`, with category filtering and date sorting.
- `index.html` → `js/latestposts.js` fills the "Latest Blog Posts" list with the 5 newest posts by date (`latest_count` in that file). The `<noscript>` list under it is a hand-maintained fallback that isn't updated automatically.

Each post is a hand-written `blog/blogNNN.html` (3-digit zero-padded number) with Previous / All Posts / Next buttons in `.navigation-buttons`.

Categories are `life`, `philosophy`, `album_recs`, `gaming`, `movies`, `best`. Adding one requires changing the `CATEGORIES` list in `new_post.py`, a `case` in `createBlogConstruct` in `blogscripts.js`, and a radio button in `blog.html`.

**New posts:** run `python3 new_post.py` from the repo root (interactive). It creates the next `blog/blogNNN.html` from a template, adds a "Next →" link to the previous post, and adds an entry to `page_listing`. It inserts before the last `\n};` in `js/posts.js`, so keep `page_listing` as the only object in that file. Afterward, write the post body inside `.post-content`.

`blog/posts/*.md` holds rough drafts in Markdown. They aren't rendered; the published text is converted by hand into the post's HTML (use `<p>`, and `<h3 class="subtitle">` for section headings).

## Weekly charts

Each chart is a `charts/postNNN.html` page plus a `charts/photoNNN.jpg` image, with a card on `charts.html` (newest first).

**New charts:** run `python3 new_chart.py <image path>` from the repo root (interactive). The default title covers the most recent Friday–Thursday week, e.g. `Top 25 Albums · Week of Nov 6–12, 2026`. The script:

- converts the image to JPG, at most 1200px wide;
- creates the page with a unique title, meta description, alt text, and Open Graph tags (absolute `https://mysticsynth.net/...` URLs, so shared links preview with the chart image);
- adds a "Next →" link to the previous chart;
- inserts a card at the top of `charts.html`, right after the literal text `<main>\n\n`, so keep that intact;
- slices the top five covers (the first row of the Topsters 5×5 grid) out of the full-size original image into `charts/covers/NNN-1.jpg` … `-5.jpg` (at most 300px), measuring the grid on each image because its scale depends on how wide the album list is. If the grid doesn't measure cleanly it warns and saves no covers;
- rewrites `js/charts.js` (`latest_chart`: number, title, link, image, covers) and bumps its `?v=` in `index.html`.

The homepage's "Now Listening" section (`js/nowlistening.js`) reads `latest_chart` and shows the five covers in one row, each linking to that chart, plus links to the chart and to `charts.html`. If `covers` is empty it shows the whole chart image instead. Nothing on the homepage needs editing by hand each week.

`python3 new_chart.py --covers NNN [original image]` remakes the covers and `js/charts.js` for an existing chart (without an image it slices `charts/photoNNN.jpg`, the 1200px copy, so the covers come out smaller). Charts 001–003 come from a different generator (no 5×5 grid) and can't be sliced.
