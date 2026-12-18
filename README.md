# House of Prominance · Delhi — WPBakery Raw HTML build

## Folder
- `dist/wpbakery-raw-html.html` – **paste this** into a WPBakery *Raw HTML* element
- `dist/preview.html` – open locally in a browser to preview (uses `../images`)
- `images/` – all optimised images (upload to WordPress)
- `wordpress-form-handler.php` – makes the "Request a visit" form email `hop@prominance.com`
- `src/snippet.html` + `build.py` – editable source and the build script

## Install (5 steps)
1. **Upload `images/`** to your site, e.g. via FTP/File Manager to `wp-content/uploads/house-of-prominance/`
   (Media Library uploads also work, but their URLs get date folders, so FTP is easier).
2. **Build with your URL:**
   `python build.py https://YOURSITE.com/wp-content/uploads/house-of-prominance`
   (or just open `dist/wpbakery-raw-html.html` and find/replace `https://YOUR-SITE.com/wp-content/uploads/house-of-prominance`).
3. In WPBakery: add a **Row → "Stretch row and content (no paddings)"** (Row settings → Layout), add a **Raw HTML** element and paste the file's contents.
   The page also forces itself full-width with a small script if the row isn't stretched.
4. Install the form handler: Code Snippets plugin → new PHP snippet → paste `wordpress-form-handler.php` (without the opening `<?php`).
5. Optional: hide the theme's own header/footer on this page (the design has its own).

## Notes
- All CSS is scoped to `.hop`; JS is a single IIFE, so it won't collide with your theme/plugins.
- Fonts (Playfair Display, Poppins, Manrope) load from Google Fonts.
- Nav links and buttons are in-page anchors (`#hop-house`, `#hop-collections`, `#hop-manufacturing`, `#hop-visit`).
- To post the form elsewhere (Formspree, CRM, Zapier) set `data-endpoint="https://…"` on `<form id="hop-form">`;
  it must answer with JSON `{"success":true}`.

## Smooth scroll / animation (GSAP)
- Smooth scrolling uses **Lenis** driven by **GSAP's ticker**; scroll animations use **GSAP + ScrollTrigger**
  (reveals, image parallax, hero fade, counters). Libraries load from the jsDelivr CDN (GSAP 3.12.5, Lenis 1.1.20),
  and are skipped if your theme already loads GSAP/Lenis.
- If the CDN is blocked, the page falls back to native scrolling with simple fade-ins.
- Visitors with "reduce motion" enabled get no smooth-scroll or animation.
- Tune feel in `src/snippet.html` → `new Lenis({ duration: 1.25, ... })` (higher duration = smoother/slower), then run `python build.py`.
- If your theme already has its own smooth-scroll script, disable one of them to avoid double smoothing.
