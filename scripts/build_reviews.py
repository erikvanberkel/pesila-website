#!/usr/bin/env python3
"""Bake the latest Google reviews into index.html at deploy time.

With the reviews in the HTML they are visible without JavaScript, the Maps
script is no longer loaded in the browser, and the rating in the structured
data stays up to date.

    GOOGLE_MAPS_API_KEY=... python scripts/build_reviews.py
    python scripts/build_reviews.py --from-file response.json   # offline test

Any failure leaves index.html untouched and exits 0: the page then falls back
to loading the reviews in the browser, as before. Standard library only.
"""

import html
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACE_ID = "ChIJayy_TwM1xEcRGWhh99q1o48"
MIN_RATING = 4
MAX_REVIEWS = 4


def fetch():
    if "--from-file" in sys.argv:
        return json.loads(Path(sys.argv[sys.argv.index("--from-file") + 1]).read_text(encoding="utf-8"))

    key = os.environ.get("GOOGLE_MAPS_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_MAPS_API_KEY is not set")
    request = urllib.request.Request(
        f"https://places.googleapis.com/v1/places/{PLACE_ID}?languageCode=nl",
        headers={
            "X-Goog-Api-Key": key,
            "X-Goog-FieldMask": "rating,userRatingCount,reviews",
            # The key is restricted to the website; identify as the website.
            "Referer": "https://www.pesila.nl/",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def stars(rating):
    full = int(rating)
    half = rating - full >= 0.5
    return "".join("★" if i < full or (i == full and half) else '<span class="empty-star">★</span>' for i in range(5))


def render(place):
    rating = float(place["rating"])
    count = int(place["userRatingCount"])
    reviews = [r for r in place.get("reviews", []) if r.get("rating", 0) >= MIN_RATING and (r.get("text") or {}).get("text")]
    reviews.sort(key=lambda r: r.get("publishTime", ""), reverse=True)
    reviews = reviews[:MAX_REVIEWS]
    if not reviews:
        raise RuntimeError("no usable reviews in the response")

    summary = f"""<div id="review-summary">
            <div class="review-summary">
              <div class="rating-number">{rating:.1f}</div>
              <div class="star-rating">{stars(rating)}</div>
              <div class="rating-count">Gebaseerd op {count}+ recensies op Google</div>
            </div>
          </div>"""

    cards = "\n".join(
        f"""            <div class="col-xl-3 col-md-6 mb-4">
              <article class="testimonial-card">
                <div class="star-rating">{stars(r["rating"])}</div>
                <p class="card-text">"{html.escape(r["text"]["text"])}"</p>
                <cite class="review-author">{html.escape((r.get("authorAttribution") or {}).get("displayName") or "Anoniem")}</cite>
              </article>
            </div>"""
        for r in reviews
    )
    container = f'<div class="row" data-static="true" id="google-reviews">\n{cards}\n          </div>'
    return rating, count, summary, container


def replace_once(text, pattern, replacement):
    result, n = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    if n != 1:
        raise RuntimeError(f"pattern not found in index.html: {pattern}")
    return result


def main():
    try:
        rating, count, summary, container = render(fetch())
        path = ROOT / "index.html"
        page = path.read_text(encoding="utf-8")
        page = replace_once(page, r'<div id="review-summary"></div>', summary)
        page = replace_once(page, r'<div class="row" id="google-reviews">.*?</noscript>\s*</div>', container)
        page = replace_once(page, r'"ratingValue": "[^"]*"', f'"ratingValue": "{rating:.1f}"')
        page = replace_once(page, r'"reviewCount": "[^"]*"', f'"reviewCount": "{count}"')
        path.write_text(page, encoding="utf-8", newline="\n")
        print(f"Baked reviews into index.html (rating {rating:.1f}, {count} reviews)")
    except Exception as error:  # never break the deploy over reviews
        print(f"::warning::Reviews not baked in, the page will load them in the browser instead: {error}")


if __name__ == "__main__":
    main()
