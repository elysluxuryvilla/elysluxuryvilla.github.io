# ELYS website: handover notes

`elys-website/` is the whole site. Upload its contents to the web root of www.elysluxuryvilla.com.
Plain HTML, CSS and JS; no build step is needed to host it.

## Pages
| File | Page |
|---|---|
| index.html | Home |
| zephyr-pool-villa-kuttikkanam.html | Zephyr Pool Villa (gallery, walkthrough video) |
| elys-luxury-villa-kuttikkanam.html | Elys Luxury Villa (photo placeholder until photos arrive) |
| 6-bedroom-villa-kuttikkanam.html | Full estate, with comparison of the three ways to stay |
| places-to-visit-in-kuttikkanam.html | Places to visit + how to reach (from Kochi, Kottayam) |
| contact.html | Numbers, email, map, enquiry form (opens WhatsApp or email; no server) |
| privacy-policy.html, terms-and-conditions.html, refund-cancellation-policy.html | Text carried over from the Wix site |
| 404.html | Not-found page |

## Launch-day checklist
1. Hosting: GitHub Pages. Push the contents of `elys-website/` to the repository root (or /docs) and
   enable Pages. `CNAME` (www.elysluxuryvilla.com) and `.nojekyll` are included.
2. Old Wix addresses: GitHub Pages can't send true 301s, so they are handled like this:
   /privacy-policy serves privacy-policy.html automatically (same path, no redirect needed);
   /copy-of-privacy-policy and /copy-of-terms-conditions are small redirect pages (instant refresh +
   canonical) to terms-and-conditions.html and refund-cancellation-policy.html.
3. DNS: CNAME record www → <github-user>.github.io, plus A records for the bare domain
   (185.199.108.153, .109.153, .110.153, .111.153). Then tick "Enforce HTTPS" in Pages settings,
   and check the Google Business Profile website link.
4. Submit https://www.elysluxuryvilla.com/sitemap.xml in Google Search Console.
5. Test schema at https://search.google.com/test/rich-results.

## Still to supply / check
- Elys photos (18) and the Google Maps pin (9.5856642, 76.9716798) are in. Address confirmed by the owner.
- Images are split by villa: assets/img/elys/ and assets/img/zephyr/. Original photos are in /photos/elys and /photos/zephyr in the project folder.
- To add photos later: WebP in the villa folder (1600 and 800 wide for landscape), then list them in build.py.
- Distances on the Kuttikkanam guide are approximate; adjust if you know better figures.
- When Zephyr goes live on the OTAs, update the "being added" line on zephyr-pool-villa-kuttikkanam.html.

## Editing
Text lives in `build.py` (header, footer and schema are shared). Edit it and run `python3 build.py`
to regenerate the HTML. Small edits can also be made straight in the .html files.
Media: images are WebP in assets/img; walkthrough loop (12 s, muted, ~1 MB) and full video (~10 MB,
loads only when the visitor presses play) are in assets/video. Fonts are self-hosted (Cormorant Garamond, Jost).
