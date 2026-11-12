# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Static HTML website for Pesila Thai Massage (www.pesila.nl), a Thai massage salon in Rotterdam, Netherlands. Deployed via GitHub Actions to GitHub Pages.

## Development Commands

```bash
# Local development (no build required)
python -m http.server 8000    # or: npx http-server

# Deploy (via GitHub Actions)
git push origin master        # Triggers workflow, injects secrets, deploys

# Preview exactly what gets deployed (output in _site/, not committed)
python scripts/build_site.py

# Regenerate the massage landing pages after editing a service card
python scripts/build_service_pages.py

# Code formatting
npx prettier --write .        # Uses .editorconfig
```

## Architecture

### Single-Page Pattern with SEO Redirects
- `index.html` - Main SPA with all content (anchor navigation)
- `gallery.html` - Photo gallery with modal viewer
- `<massage>/index.html` (10 directories) - Landing page per massage, **generated** from the service cards in `index.html` by `scripts/build_service_pages.py`. Never edit these by hand: change the card in `index.html` and re-run the script (the deploy workflow runs it too)
- `about/`, `contact/`, `service/`, `boeken/` - Meta refresh redirects to preserve old URLs
- `scripts/build_reviews.py` - Deploy-time step that bakes Google reviews into `index.html`; on failure the page loads them in the browser instead

### Key Files
- `css/main.css` - All styles: global rules with CSS variables (theming), homepage styles at the end
- `css/bootstrap.min.css` - Full Bootstrap; the deploy strips unused rules with PurgeCSS, so any Bootstrap class used in the HTML keeps working
- `scripts/build_site.py` - Copies only the publishable files to `_site/` and fills in API key, cache-busting version, sitemap dates and copyright year. New top-level asset folders or root files must be added there to be published
- `images/services/*.avif` - Service images (10 services)
- `images/gallery/w{320,640,1280,1920}/` - Responsive gallery images

### CSS Variables (main.css)
```css
--primary-color: #604429;      /* WCAG AAA compliant brown */
--primary-color-light: #6b4e31; /* Original brand color */
--secondary-color: #8b6f47;    /* Hover states */
--background-color: #f8f4ef;   /* Warm off-white */
--text-color: #333;
```

### JavaScript Structure (inline in index.html; cookie consent in `js/consent.js`)
```javascript
CONFIG = { vacation, google, validation }  // Centralized constants
handleVacationNotices()   // Date-based visibility
initFormValidation()      // Email OR phone required
initServiceCards()        // Expand/collapse
GoogleReviews.init()      // Dynamic loading with cache
```

## External Integrations

| Service | Purpose | Fallback |
|---------|---------|----------|
| Treatwell Widget | Booking | Links to widget.treatwell.nl/salon/482688/menu/ |
| FormSubmit.co | Contact form | Phone/email displayed |
| Google Maps API | Reviews | External link to Google Reviews |
| Google Analytics | Tracking | Site works without it |

## GitHub Secrets

The Google Maps API key is stored as a GitHub secret and injected during deployment.

**Required secret:** `GOOGLE_MAPS_API_KEY`

To set up (repository owner):
1. Go to repository Settings → Secrets and variables → Actions
2. Click "New repository secret"
3. Name: `GOOGLE_MAPS_API_KEY`, Value: the API key

For local development, Google Reviews will not load (requires valid API key). The site gracefully degrades to show a link to Google Reviews instead.

## Important Conventions

### Language
All user-facing content is in **Dutch** (lang="nl"). Maintain this for any additions.

### Image Format Priority
AVIF → WebP → JPG/PNG (use `<picture>` element with fallbacks)

### Responsive Images
Four breakpoints: 320px, 640px, 1280px, 1920px in `images/gallery/w*/`

### Accessibility Requirements
- WCAG 2.2 Level AA compliant - maintain this standard
- All images need descriptive Dutch alt text
- Focus indicators: 3px solid primary color
- Interactive elements need `scroll-margin-top: 5rem` (fixed navbar)
- Minimum touch target: 24×24px

### Progressive Enhancement
- Core functionality must work without JavaScript
- All forms work without JS (FormSubmit.co handles submission)
- Mobile nav toggle is CSS-only (checkbox hack)

### Git Commits
- Do NOT add Claude references, co-author tags, or "Generated with Claude Code" to commit messages
- Keep commit messages concise and focused on what changed

## Business Context

- **Address**: Schiedamseweg 17A, 3026 AB Rotterdam
- **Phone**: +31623899709
- **Email**: pesilawellness@gmail.com
- **Important**: Site explicitly states "GEEN EROTIEK" (no erotic services) - this is culturally important for Thai massage businesses in Netherlands
