#!/usr/bin/env python3
"""Generate one landing page per massage from the service cards in index.html.

index.html stays the single source of truth for names, descriptions and
prices. Run this after changing a service card:

    python scripts/build_service_pages.py

The deploy workflow runs it too, so the published pages can never drift from
the homepage. Standard library only.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.pesila.nl"

# <h3 id> of the card in index.html -> directory of the landing page.
# Existing directories keep their old URLs.
SLUGS = {
    "traditional-massage": "traditionele-thaise-massage",
    "aroma-massage": "aroma-oliemassage",
    "foot-massage": "voetenmassage",
    "neck-shoulder-massage": "nek-schouder-hoofdmassage",
    "hot-stone-massage": "hotstone-massage",
    "duo-massage": "duo-massage",
    "pregnancy-massage": "zwangerschapmassage",
    "sports-massage": "sportmassage",
    "deep-tissue-massage": "deep-tissue",
    "herbal-massage": "kruidenstempelmassage",
}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_services(index_html):
    ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', index_html, re.S)
    business = next(data for data in map(json.loads, ld_blocks) if "hasOfferCatalog" in data)
    summaries = {offer["itemOffered"]["name"].lower(): offer["itemOffered"]["description"] for offer in business["hasOfferCatalog"]["itemListElement"]}

    services = []
    for card in re.findall(r'<details class="service-card".*?</details>', index_html, re.S):
        card_id, heading = re.search(r'<h3 id="([^"]+)">(.*?)</h3>', card, re.S).groups()
        name = squash(re.sub(r"<span.*?</span>", "", heading, flags=re.S))
        alt, image = re.search(r'<img alt="([^"]*)" loading="lazy" src="([^"]+)"', card).groups()
        body = card.split('<div class="service-detail-inner">', 1)[1].split('<div class="pricing-table">', 1)[0]
        paragraphs = [squash(p) for p in re.findall(r"<p>(.*?)</p>", body, re.S)]
        prices = [(squash(duration), int(price)) for duration, price in re.findall(r"<td>([^<]*min\.)</td>\s*<td>€ (\d+),-</td>", card)]

        if card_id not in SLUGS or not paragraphs or not prices or name.lower() not in summaries:
            raise SystemExit(f"Could not read service card '{card_id}' ({name}); check index.html and SLUGS")

        services.append(
            {
                "id": card_id,
                "slug": SLUGS[card_id],
                "name": name,
                "alt": html.unescape(alt),
                "image": "/" + image.lstrip("/"),
                "paragraphs": paragraphs,
                "prices": prices,
                "summary": summaries[name.lower()],
            }
        )

    if len(services) != len(SLUGS):
        raise SystemExit(f"Expected {len(SLUGS)} service cards, found {len(services)}")
    return services


def page_chrome():
    """Header and footer are taken from privacy.html so there is one copy to maintain."""
    shell = read("privacy.html")
    header = re.search(r"    <header>.*?</header>\n", shell, re.S).group(0)
    footer = re.search(r"    <!-- Footer -->\n.*?</footer>\n", shell, re.S).group(0)
    return header.replace('src="images/', 'src="/images/'), footer


def render(service, services, header, footer):
    name = service["name"]
    url = f"{SITE}/{service['slug']}/"
    lowest = min(price for _, price in service["prices"])
    description = f"{service['summary']} Vanaf € {lowest},- bij Pesila Thai Massage in Rotterdam-West. Boek direct online."
    esc = html.escape

    paragraphs = "\n".join(f"            <p>{p}</p>" for p in service["paragraphs"])
    rows = "\n".join(f"                <tr>\n                  <td>{duration}</td>\n                  <td>€ {price},-</td>\n                </tr>" for duration, price in service["prices"])
    others = "\n".join(f'              <li><a href="/{other["slug"]}/">{other["name"]}</a></li>' for other in services if other is not service)

    structured = [
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": name,
            "serviceType": "Massage",
            "description": service["summary"],
            "url": url,
            "image": SITE + service["image"],
            "areaServed": "Rotterdam",
            "provider": {
                "@type": "HealthAndBeautyBusiness",
                "@id": f"{SITE}/#business",
                "name": "Pesila Thai Massage",
                "telephone": "+31623899709",
                "url": SITE,
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "Schiedamseweg 17A",
                    "addressLocality": "Rotterdam",
                    "postalCode": "3026 AB",
                    "addressCountry": "NL",
                },
            },
            "offers": [{"@type": "Offer", "name": f"{name} {duration}", "price": str(price), "priceCurrency": "EUR"} for duration, price in service["prices"]],
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": name, "item": url},
            ],
        },
    ]
    ld = "\n".join(f'    <script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>' for block in structured)

    return f"""<!doctype html>
<!-- Generated by scripts/build_service_pages.py from index.html. Do not edit by hand. -->
<html lang="nl">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{esc(name)} Rotterdam | Pesila Thai Massage</title>
    <meta name="description" content="{esc(description)}" />
    <meta name="robots" content="index, follow" />
    <meta name="color-scheme" content="only light" />
    <meta name="theme-color" content="#604429" />
    <link rel="canonical" href="{url}" />
    <meta property="og:title" content="{esc(name)} in Rotterdam | Pesila Thai Massage" />
    <meta property="og:description" content="{esc(description)}" />
    <meta property="og:locale" content="nl_NL" />
    <meta property="og:url" content="{url}" />
    <meta property="og:site_name" content="Pesila Thai Massage" />
    <meta property="og:type" content="website" />
    <meta property="og:image" content="{SITE}/images/og-image.jpg" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="preload" href="/fonts/dm-sans-latin.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="preload" href="/fonts/playfair-display-latin.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="/css/bootstrap.min.css?v=__VERSION__" />
    <link rel="stylesheet" href="/css/main.css?v=__VERSION__" />
    <script defer src="/js/consent.js?v=__VERSION__"></script>
    <link rel="icon" type="image/png" href="/images/icon.png" />
{ld}
  </head>
  <body>
    <a class="skip-link" href="#main-content">Spring naar hoofdinhoud</a>
    <!-- Navigation -->
{header}
    <main id="main-content">
      <section aria-labelledby="service-heading" class="service-page">
        <div class="container">
          <nav aria-label="Kruimelpad" class="breadcrumb-nav">
            <a href="/">Home</a>
            <span aria-hidden="true">›</span>
            <a href="/index.html#services">Massages</a>
            <span aria-hidden="true">›</span>
            <span aria-current="page">{name}</span>
          </nav>
          <h1 class="section-title" id="service-heading">{name} in Rotterdam</h1>
          <div class="legal-text">
            <img alt="{esc(service["alt"])}" class="service-page-image" decoding="async" fetchpriority="high" src="{service["image"]}" />
{paragraphs}

            <h2>Prijzen</h2>
            <div class="pricing-table">
              <table aria-label="Prijzen voor {esc(name)}">
                <tr>
                  <th scope="col">Duur</th>
                  <th scope="col">Prijs</th>
                </tr>
{rows}
              </table>
            </div>
            <p class="service-page-cta"><a class="btn btn-primary btn-custom" href="/index.html#booking">Boek deze massage</a></p>

            <h2>Goed om te weten</h2>
            <ul>
              <li>Wij zijn elke dag open van 10:00 tot 21:00.</li>
              <li>Je vindt ons op Schiedamseweg 17A in Rotterdam-West, op 2 minuten lopen van station Delfshaven (metro A, B en C, tram 8).</li>
              <li>Reserveren is aan te raden. Annuleren is kosteloos tot 24 uur voor je afspraak.</li>
              <li>Betalen kan contant of met pin, na afloop van de behandeling.</li>
              <li>Wij bieden uitsluitend professionele therapeutische massages in een respectvolle omgeving.</li>
            </ul>
            <p>Heb je een vraag over deze massage? Bel <a href="tel:+31623899709">06-23899709</a> of bekijk de <a href="/index.html#faq">veelgestelde vragen</a>.</p>

            <h2>Andere massages</h2>
            <ul class="service-page-links">
{others}
            </ul>
          </div>
        </div>
      </section>
    </main>

{footer}
    <!-- Sticky booking button (mobile only) -->
    <a class="mobile-book-bar" href="/index.html#booking">Boek nu</a>

    <script defer data-api-url="https://pesila-ai-receptionist-production.up.railway.app" src="https://pesila-ai-receptionist-production.up.railway.app/static/chat-widget.js"></script>
  </body>
</html>
"""


def main():
    services = parse_services(read("index.html"))
    header, footer = page_chrome()
    for service in services:
        target = ROOT / service["slug"] / "index.html"
        target.parent.mkdir(exist_ok=True)
        target.write_text(render(service, services, header, footer), encoding="utf-8", newline="\n")
        print(f"wrote {target.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
