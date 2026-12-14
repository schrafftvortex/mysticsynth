#!/usr/bin/env python3
"""
Mystic Synth - New Chart Generator
Run this from your mysticsynth root folder: python3 new_chart.py <image path>

It also slices the top five covers (the first row of the Topsters 5x5 grid)
out of the original image for the homepage's Now Listening strip, and records
the newest chart in js/charts.js.

To (re)make the covers for an existing chart without creating a new post:
    python3 new_chart.py --covers NNN [original image path]
(without an image path it slices charts/photoNNN.jpg, the 1200px copy)
"""

import json
import os
import re
import sys
from datetime import date, datetime, timedelta
from html import escape, unescape

from PIL import Image, ImageOps

# ── CONFIG ─────────────────────────────────────────────────────────────────────
CHARTS_DIR    = "charts"
CHARTS_INDEX  = "charts.html"
SITE_URL      = "https://mysticsynth.net"
MAX_WIDTH     = 1200
COVERS_DIR    = "charts/covers"
COVER_PX      = 300             # saved cover size (smaller covers are kept as they are)
LATEST_JS     = "js/charts.js"
HOME_PAGE     = "index.html"
GRID          = 5               # Topsters grid: 5 x 5 covers
# ───────────────────────────────────────────────────────────────────────────────


def next_chart_number(charts_dir):
    """Find the highest existing postXXX.html and return the next number."""
    nums = [
        int(m.group(1)) for f in os.listdir(charts_dir)
        if (m := re.fullmatch(r"post(\d{3})\.html", f))
    ]
    return max(nums) + 1 if nums else 1


def chart_week(today):
    """Return (friday, thursday) for the most recent Fri–Thu week ending on or before today."""
    thursday = today - timedelta(days=(today.weekday() - 3) % 7)
    return thursday - timedelta(days=6), thursday


def format_week(start, end):
    """Format a date range like 'Nov 6–12, 2026' or 'Oct 30–Nov 5, 2026'."""
    if start.year != end.year:
        return f"{start:%b} {start.day}, {start.year}–{end:%b} {end.day}, {end.year}"
    if start.month != end.month:
        return f"{start:%b} {start.day}–{end:%b} {end.day}, {end.year}"
    return f"{start:%b} {start.day}–{end.day}, {end.year}"


def load_image(path):
    """Open an image and return it as a full-size RGB image."""
    img = Image.open(path)
    img.load()
    img = ImageOps.exif_transpose(img)

    # Flatten transparency onto white so PNG charts convert cleanly to JPG
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.getchannel("A"))
        img = background
    else:
        img = img.convert("RGB")

    return img


def shrink(img):
    """Return the image at most MAX_WIDTH wide."""
    if img.width > MAX_WIDTH:
        height = round(img.height * MAX_WIDTH / img.width)
        img = img.resize((MAX_WIDTH, height), Image.LANCZOS)
    return img


# ── Cover slicing ─────────────────────────────────────────────────────────────
# A Topsters export is a title strip on top, then a 5x5 grid of square covers
# on black with equal gaps, and the album list in a column on the right. How
# big the grid is depends on how wide that list is, so the grid is measured on
# each image instead of using fixed numbers.

def _runs(flags):
    """Return (start, end) index pairs for each stretch of True values."""
    out, start = [], None
    for i, flag in enumerate(list(flags) + [False]):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _lit(values):
    """True if a scanline has picture content, not just the black background.
    Counts bright pixels instead of averaging, so a dark cover next to a
    bright one doesn't make the line look like a gap."""
    bright = sum(1 for v in values if v > 40)
    return bright >= max(2, len(values) // 100)


def find_grid(img):
    """Measure the Topsters grid. Returns (cover_size, [x of each column], [y of each row])
    or raises ValueError explaining what didn't fit."""
    gray = img.convert("L")
    W, H = gray.size
    px = gray.load()
    step = max(1, W // 600)  # sample every few pixels on big images

    # Rows: scan the left 40% of the image, which is grid on every chart
    left = int(W * 0.4)
    row_lit = [_lit([px[x, y] for x in range(0, left, step)]) for y in range(H)]
    rows = [r for r in _runs(row_lit) if r[1] - r[0] + 1 >= H * 0.08]
    if len(rows) != GRID:
        raise ValueError(f"found {len(rows)} rows of covers, expected {GRID}")
    sizes = [b - a + 1 for a, b in rows]
    size = round(sum(sizes) / GRID)
    if max(sizes) - min(sizes) > max(3, size * 0.04):
        raise ValueError(f"rows aren't all the same height: {sizes}")
    pitch = (rows[-1][0] - rows[0][0]) / (GRID - 1)
    ys = [a for a, _ in rows]

    # Columns: scan the full height of the grid, so each column averages
    # over five covers; keep the stretches that are one cover wide
    top, bottom = rows[0][0], rows[-1][1]
    ystep = max(1, (bottom - top) // 300)
    col_lit = [_lit([px[x, y] for y in range(top, bottom, ystep)]) for x in range(W)]
    cols = [c for c in _runs(col_lit) if abs((c[1] - c[0] + 1) - size) <= max(3, size * 0.06)]
    xs = [a for a, _ in cols[:GRID]]
    if len(xs) == GRID and all(abs((xs[i + 1] - xs[i]) - pitch) <= max(3, pitch * 0.03) for i in range(GRID - 1)):
        return size, xs, ys

    # A very dark cover can hide its own edges. Fall back to the spacing the
    # rows give, if the columns we did find line up with it
    # (only columns inside the grid count; the album list to the right can
    # contain a stretch of text that happens to be one cover wide)
    gap = pitch - size
    guess = [round(gap + i * pitch) for i in range(GRID)]
    found = [a for a, _ in cols if a < guess[-1] + size]
    if len(found) >= GRID - 2 and all(any(abs(f - g) <= max(3, size * 0.04) for g in guess) for f in found):
        return size, guess, ys
    raise ValueError(f"columns don't line up (found x = {found}, expected about {guess})")


def slice_top_five(img):
    """Return the five covers of the first row, left to right, as square images."""
    size, xs, ys = find_grid(img)
    covers = []
    for x in xs:
        cover = img.crop((x, ys[0], x + size, ys[0] + size))
        if size > COVER_PX:
            cover = cover.resize((COVER_PX, COVER_PX), Image.LANCZOS)
        covers.append(cover)
    return covers, size


def save_covers(img, num_str):
    """Slice and save the top five covers. Returns their paths, or [] if the grid didn't measure cleanly."""
    try:
        covers, size = slice_top_five(img)
    except ValueError as e:
        print(f"\n⚠️  Couldn't find the 5x5 cover grid ({e}).")
        print("    The homepage will show the whole chart image instead of five covers.")
        return []
    os.makedirs(COVERS_DIR, exist_ok=True)
    paths = []
    for i, cover in enumerate(covers, 1):
        path = f"{COVERS_DIR}/{num_str}-{i}.jpg"
        cover.save(path, "JPEG", quality=88, optimize=True, progressive=True)
        paths.append(path)
    print(f"✅  Created:  {COVERS_DIR}/{num_str}-1.jpg … -5.jpg  (covers were {size}px, saved at {min(size, COVER_PX)}px)")
    return paths


def write_latest_chart(num_str, title, covers):
    """Rewrite js/charts.js with the newest chart, and bump its ?v= on the homepage."""
    data = {
        "num": num_str,
        "title": title,
        "link": f"charts/post{num_str}.html",
        "image": f"charts/photo{num_str}.jpg",
        "covers": covers,
    }
    js = (
        "// The newest weekly chart, for the homepage's Now Listening strip (js/nowlistening.js).\n"
        "// new_chart.py rewrites this file every week; don't edit it by hand.\n"
        f"const latest_chart = {json.dumps(data, indent=4, ensure_ascii=False)};\n"
    )
    with open(LATEST_JS, "w", encoding="utf-8") as f:
        f.write(js)
    print(f"✅  Updated:  {LATEST_JS}  (latest chart for the homepage)")

    with open(HOME_PAGE, "r", encoding="utf-8") as f:
        content = f.read()
    updated, count = re.subn(
        r"js/charts\.js\?v=(\d+)",
        lambda m: f"js/charts.js?v={int(m.group(1)) + 1}",
        content,
    )
    if count:
        with open(HOME_PAGE, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"✅  Updated:  {HOME_PAGE}  (bumped charts.js ?v= to refresh caches)")
    else:
        print(f"⚠️   No charts.js?v= link found in {HOME_PAGE}; bump it by hand.")


def chart_title(num_str):
    """Read an existing chart's title from its page."""
    with open(os.path.join(CHARTS_DIR, f"post{num_str}.html"), encoding="utf-8") as f:
        m = re.search(r'<h2 class="post-title">(.*?)</h2>', f.read(), re.S)
    return unescape(m.group(1).strip()) if m else f"Chart {num_str}"


def covers_only(num_str, image_path=None):
    """Make the covers and js/charts.js for an existing chart."""
    image_path = image_path or os.path.join(CHARTS_DIR, f"photo{num_str}.jpg")
    if not os.path.isfile(os.path.join(CHARTS_DIR, f"post{num_str}.html")):
        print(f"\n❌  There's no chart {num_str} (charts/post{num_str}.html).")
        return
    img = load_image(image_path)
    covers = save_covers(img, num_str)
    write_latest_chart(num_str, chart_title(num_str), covers)


def alt_text(title):
    """Describe the chart image for screen readers and link previews."""
    return f"Album chart: {title}"


def build_html(num_str, title, blurb, description, date_str, prev_str, width, height):
    """Return the full HTML for a new chart post."""

    t = escape(title)
    alt = escape(alt_text(title))
    page_url = f"{SITE_URL}/charts/post{num_str}.html"
    image_url = f"{SITE_URL}/charts/photo{num_str}.jpg"

    prev_link = f'\n    <a href="post{prev_str}.html" class="nav-button">← Previous</a>' if prev_str else ''
    blurb_html = f'\n            <p><br>{escape(blurb)}<br><br></p>' if blurb else ''

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{escape(description)}">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Mystic Synth">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{page_url}">
  <meta property="og:image" content="{image_url}">
  <meta property="og:image:width" content="{width}">
  <meta property="og:image:height" content="{height}">
  <meta property="og:image:alt" content="{alt}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/favicon/apple-touch-icon.png">
  <link rel="stylesheet" href="../css/styles.css?v=17">
  <link href="https://fonts.googleapis.com/css2?family=Funnel+Display&display=swap" rel="stylesheet">
  <title>{t} | Mystic Synth</title>
</head>
<body>
<header>
    <div class="hero">
        <h1><span class="wordmark-mystic">Mystic</span> <span class="wordmark-synth">Synth</span></h1>
        <p>Digging in deep now.</p>
    </div>
    <script src="../js/taglines.js?v=1"></script>
    <nav>
        <ul>
            <li><a href="../index.html">Home</a></li>
            <li><a href="../about.html">About</a></li>
            <li><a href="../mymusic.html">My Music</a></li>
            <li><a href="../links.html">Links</a></li>
            <li><a href="../gallery.html">Gallery</a></li>
            <li><a href="../charts.html" class="active">Charts</a></li>
            <li><a href="../blog.html">Blog</a></li>
        </ul>
    </nav>
</header>

<!-- Previous and Next Buttons -->
<div class="navigation-buttons">{prev_link}
</div>

<main>
    <section class="posts">
        <!-- Post {int(num_str)} -->
        <article class="post">
            <div class="post-date">{date_str}</div>
            <h2 class="post-title">{t}</h2>{blurb_html}
            <img src="../charts/photo{num_str}.jpg" alt="{alt}" class="post-image" data-lightbox title="Click to enlarge">
        </article>
    </section>
</main>

    <footer>
        <p>&copy; {datetime.now().year} Mystic Synth</p>
    </footer>
    <script src="../js/lightbox.js?v=1" defer></script>
</body>

</html>
"""


def add_next_link(prev_path, num_str):
    """Add a Next → link to the previous chart post's navigation buttons."""
    with open(prev_path, "r", encoding="utf-8") as f:
        content = f.read()

    if f'post{num_str}.html' in content:
        return False

    m = re.search(r'<div class="navigation-buttons">.*?\n(\s*)</div>', content, re.S)
    if not m:
        print(f"\n⚠️  Could not find navigation buttons in {prev_path} — please add the Next link manually.")
        return False

    insert_at = m.start(1)
    link = f'    <a href="post{num_str}.html" class="nav-button">Next →</a>\n'
    content = content[:insert_at] + link + content[insert_at:]

    with open(prev_path, "w", encoding="utf-8") as f:
        f.write(content)

    return True


def inject_into_charts_index(index_path, num_str, title, date_str):
    """Insert a new card at the top of charts.html."""
    with open(index_path, "r", encoding="utf-8") as f:
        content = f.read()

    insert_marker = "<main>\n\n"
    if insert_marker not in content:
        print(f"\n⚠️  Could not auto-update {index_path} — please add the card manually.")
        return False

    alt = escape(alt_text(title))
    card = f"""    <section class="posts">
        <!-- Post {int(num_str)} -->
        <article class="post">
            <div class="post-date">{date_str}</div>
            <h2 class="post-title">{escape(title)}</h2>
            <a href="charts/post{num_str}.html">
                <img src="charts/photo{num_str}.jpg" alt="{alt}" class="post-image">
            </a>
        </article>
    </section>

"""

    updated = content.replace(insert_marker, insert_marker + card, 1)

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(updated)

    return True


def main():
    print("=" * 50)
    print("  📊  Mystic Synth — New Chart Generator")
    print("=" * 50)

    if len(sys.argv) >= 3 and sys.argv[1] == "--covers":
        covers_only(sys.argv[2].zfill(3), sys.argv[3] if len(sys.argv) > 3 else None)
        return

    if len(sys.argv) != 2:
        print("\nUsage: python3 new_chart.py <image path>")
        print("       python3 new_chart.py --covers NNN [original image path]")
        return

    # Validate we're in the right directory
    if not os.path.isdir(CHARTS_DIR) or not os.path.isfile(CHARTS_INDEX):
        print(f"\n❌  Couldn't find '{CHARTS_DIR}/' or '{CHARTS_INDEX}'.")
        print("    Make sure you run this script from your mysticsynth root folder.")
        return

    image_path = sys.argv[1]
    if not os.path.isfile(image_path):
        print(f"\n❌  Couldn't find image '{image_path}'.")
        return

    try:
        original = load_image(image_path)
        img = shrink(original)
    except Exception as e:
        print(f"\n❌  Couldn't open '{image_path}' as an image: {e}")
        return

    num      = next_chart_number(CHARTS_DIR)
    num_str  = str(num).zfill(3)
    prev_str = str(num - 1).zfill(3) if num > 1 else None

    html_path  = os.path.join(CHARTS_DIR, f"post{num_str}.html")
    photo_path = os.path.join(CHARTS_DIR, f"photo{num_str}.jpg")
    for path in (html_path, photo_path):
        if os.path.exists(path):
            print(f"\n❌  {path} already exists — not overwriting it.")
            return

    print(f"\nNext chart number: #{num_str}")

    # Gather info
    today = date.today()
    week = format_week(*chart_week(today))
    default_title = f"Top 25 Albums · Week of {week}"

    title = input(f"\nChart title (press Enter for: {default_title}): ").strip() or default_title
    blurb = input("Optional one-line blurb (press Enter to skip): ").strip()

    if blurb:
        description = blurb
    elif title == default_title:
        description = f"My top 25 albums for the week of {week}."
    else:
        description = f"My top 25 albums: {title}."

    date_str = today.strftime("%B %d, %Y")

    # Save the image
    img.save(photo_path, "JPEG", quality=85, optimize=True, progressive=True)
    print(f"\n✅  Created:  {photo_path}  ({img.width}×{img.height})")

    # Write the HTML file
    html = build_html(num_str, title, blurb, description, date_str, prev_str, img.width, img.height)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅  Created:  {html_path}")

    # Update the previous chart's "Next →" link
    if prev_str:
        prev_path = os.path.join(CHARTS_DIR, f"post{prev_str}.html")
        if os.path.isfile(prev_path) and add_next_link(prev_path, num_str):
            print(f"✅  Updated:  {prev_path}  (added Next → link)")

    # Update charts.html
    if inject_into_charts_index(CHARTS_INDEX, num_str, title, date_str):
        print(f"✅  Updated:  {CHARTS_INDEX}  (added card at the top)")

    # Homepage Now Listening strip: top five covers, sliced from the full-size original
    covers = save_covers(original, num_str)
    write_latest_chart(num_str, title, covers)

    print(f"\n🎉  Done! Check {html_path} in a browser, then commit.\n")


if __name__ == "__main__":
    main()
