# House of Prominance · Delhi

Landing page for the House of Prominance Experience Centre, Delhi (inaugural week 23-31 Dec 2026).

## Layout
| Path | What it is |
|---|---|
| `index.html` | The site. Static, self-contained, uses `./images`. **This is what Vercel serves.** |
| `images/` | Optimised images (WebP/PNG) |
| `api/visit.js` | Vercel serverless function for the "Request a visit" form (emails via Resend) |
| `vercel.json` | Vercel config (clean URLs, caching and security headers) |
| `src/snippet.html` + `build.py` | Editable source. `python build.py` regenerates `index.html` and the WordPress file |
| `wordpress/` | WPBakery Raw HTML version + PHP form handler (see below) |

## Deploy on Vercel
1. Import this GitHub repo in Vercel. **Framework Preset: Other**; leave Build Command and Output Directory empty (root is served as-is).
2. For the form to send email, add Environment Variables (Project -> Settings -> Environment Variables), then redeploy:
   - `RESEND_API_KEY` - API key from https://resend.com
   - `VISIT_FROM` - a sender on a domain verified in Resend, e.g. `House of Prominance <noreply@yourdomain.com>`
   - `VISIT_TO` - optional, defaults to `hop@prominance.com`

   Without `RESEND_API_KEY` the form shows a friendly error with the phone number and email as fallback.

## Editing
Edit `src/snippet.html`, run `python build.py`, commit `index.html` and `wordpress/`.

## WordPress (WPBakery Raw HTML)
1. Upload `images/` to `wp-content/uploads/house-of-prominance/`.
2. `python build.py https://YOURSITE.com/wp-content/uploads/house-of-prominance`
3. Row -> "Stretch row and content (no paddings)"; add a Raw HTML element and paste `wordpress/wpbakery-raw-html.html`.
4. Add `wordpress/form-handler.php` via the Code Snippets plugin (without the opening `<?php`) so the form emails hop@prominance.com.

## Notes
- All CSS is scoped to `.hop`; fonts (Playfair Display, Poppins, Manrope) load from Google Fonts.
- Smooth scrolling: Lenis driven by GSAP's ticker; animations: GSAP + ScrollTrigger (jsDelivr CDN). Falls back to native scrolling + simple fade-ins if the CDN is blocked; honours "reduce motion".
- Tested for horizontal overflow and clipping at 23 viewport sizes (320px phones to 4K / ultrawide).
