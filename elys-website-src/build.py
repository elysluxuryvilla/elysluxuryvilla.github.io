#!/usr/bin/env python3
"""Builds the ELYS static site into ../elys-website/.

The output is plain HTML; this script only saves repeating the header,
footer and schema on every page. Edit text here and run:  python3 build.py
"""
import json, os, re, html, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'elys-website')
SITE = 'https://www.elysluxuryvilla.com/'

def icon_path(name):
    with open(os.path.join(HERE, name + '.path')) as f:
        return " " + f.read().strip()

WA_SVG = f'<svg viewBox="0 0 24 24" aria-hidden="true"><path{icon_path("whatsapp")}/></svg>'
IG_SVG = f'<svg viewBox="0 0 24 24" aria-hidden="true"><path{icon_path("instagram")}/></svg>'
FB_SVG = f'<svg viewBox="0 0 24 24" aria-hidden="true"><path{icon_path("facebook")}/></svg>'
PHONE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
ARROW_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>'
INFO_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 11v6M12 7.5v.5"/></svg>'

# ---- Business facts (keep identical to the Google Business Profile) ----
NAME = 'ELYS'
LAT, LNG = 9.5856642, 76.9716798
MAP_LINK = 'https://maps.app.goo.gl/CU9mz2zH9Xg6bypk7'
PHONE1, PHONE1_TEL, WA1 = '+91 98507 52365', '+919850752365', 'https://wa.me/919850752365'  # main number on the site
PHONE2, PHONE2_TEL, WA2 = '+91 90378 80144', '+919037880144', 'https://wa.me/919037880144'  # second number
GBP_TEL = PHONE2_TEL  # the number on the Google Business Profile: keep it as the schema telephone
WA_MAIN = WA1  # all WhatsApp buttons and the enquiry form go here
EMAIL = 'contact@elysluxuryvilla.com'
IG = 'https://www.instagram.com/elysluxuryvilla/'
FB = 'https://www.facebook.com/elys.kuttikkanam'
STREET = 'Opp. Marian Institute of Management'
LOCALITY, DISTRICT, REGION, PIN = 'Kuttikkanam', 'Peermade, Idukki', 'Kerala', '685531'
ADDRESS_LINE = f'{STREET}, {LOCALITY}, {DISTRICT}, {REGION} {PIN}'
WA_TEXT = 'https://wa.me/919850752365?text=' + 'Hello%20ELYS%2C%20I%27d%20like%20to%20check%20availability%20for%20'
def wa(stay='a stay'):
    from urllib.parse import quote
    return 'https://wa.me/919850752365?text=' + quote(f"Hello ELYS, I'd like to check availability for {stay}.")

HERO_PAGES = {'index.html', 'zephyr-pool-villa-kuttikkanam.html', 'elys-luxury-villa-kuttikkanam.html', '6-bedroom-villa-kuttikkanam.html', 'places-to-visit-in-kuttikkanam.html'}
NAV = [
    ('zephyr-pool-villa-kuttikkanam.html', 'Zephyr Pool Villa'),
    ('elys-luxury-villa-kuttikkanam.html', 'Elys Luxury Villa'),
    ('6-bedroom-villa-kuttikkanam.html', 'Full estate'),
    ('places-to-visit-in-kuttikkanam.html', 'Places to visit'),
    ('contact.html', 'Contact'),
]

# ---- Photos (all Zephyr Pool Villa) ----
PHOTOS = [  # name, alt, landscape?
    ('zephyr-exterior-hill-view-pool', 'Zephyr Pool Villa and its private pool with the Kuttikkanam hills behind', True),
    ('zephyr-pool-with-villa', 'Turquoise mosaic private pool in front of Zephyr Pool Villa, Kuttikkanam', False),
    ('zephyr-living-room-wood-ceiling', 'Living room with a vaulted wood-panelled ceiling and teal sofa', False),
    ('zephyr-living-room-stone-wall', 'Living room with a natural stone feature wall', False),
    ('zephyr-lounge-curved-sofa', 'Lounge with a curved grey sofa and warm lights', False),
    ('zephyr-kitchen-island', 'Sage-green kitchen with a marble island and bar chairs', False),
    ('zephyr-kitchen-counter', 'Kitchen counter and hob with sage-green cabinets', False),
    ('zephyr-dining-open-plan', 'Dining table in the open-plan living, dining and kitchen area', False),
    ('zephyr-dining-staircase', 'Dining area beside the staircase and mirror basin', False),
    ('zephyr-bedroom-1-vaulted', 'Bedroom with a vaulted wood ceiling and skylight window', False),
    ('zephyr-bedroom-2', 'Bedroom with a stone feature wall and wooden bed', False),
    ('zephyr-bedroom-3', 'Bedroom with a sitting area and sage cabinet', False),
    ('zephyr-bathroom', 'Bathroom with glass shower and patterned tiles', False),
    ('zephyr-exterior-front', 'Front of Zephyr Pool Villa with stone facade and black tiled gables', True),
    ('zephyr-entrance-porch', 'Entrance porch of Zephyr Pool Villa with potted plants', False),
    ('zephyr-pool', 'Close view of the private pool at Zephyr Pool Villa, Kuttikkanam', True),
    ('zephyr-garden-seating-pergola', 'Garden seating under a pergola at Zephyr', False),
    ('zephyr-terrace-bonfire-pit-hill-view', 'Bonfire pit in the open area near the pool at Zephyr, with a bench and hill view', False),
]
ELYS_PHOTOS = [  # name, alt, height at 1600 wide
    ('elys-luxury-villa-exterior-garden', 'Elys Luxury Villa in Kuttikkanam, a green and white hill villa with a lawn and garden', 900),
    ('elys-luxury-villa-dusk', 'Elys Luxury Villa lit up at dusk', 1067),
    ('elys-luxury-villa-dusk-garden', 'Elys Luxury Villa and its lawn at blue hour', 1067),
    ('elys-luxury-villa-aerial-garden', 'Aerial view of Elys Luxury Villa, its garden and the tea-covered hills', 900),
    ('elys-luxury-villa-aerial-hills', 'Elys Luxury Villa from above, with the Kuttikkanam hills behind', 900),
    ('elys-luxury-villa-mist', 'Elys Luxury Villa wrapped in morning mist', 900),
    ('elys-living-room', 'Living room at Elys with leather sofas and warm lighting', 1067),
    ('elys-living-room-wood-wall', 'Living room with a wood-panelled wall', 1067),
    ('elys-lounge-fireplace', 'Lounge with a fireplace and open kitchen behind', 1067),
    ('elys-dining-kitchen', 'Dining table and kitchen counter at Elys', 1067),
    ('elys-hall-staircase', 'Hall with a carved console and the staircase', 1067),
    ('elys-bedroom-bay-window', 'Bedroom with a bay window and soft curtains', 1067),
    ('elys-bedroom-bay-window-wide', 'Bedroom with a bay window seat and armchair', 1067),
    ('elys-bedroom-towels', 'Fresh towels laid out on a bed at Elys', 1067),
    ('elys-bedside-lamp', 'Bedside lamp and flowers by the window', 1067),
    ('elys-lounge-corner', 'Sunlit lounge corner with a sofa and side table', 1067),
    ('elys-sofa-cushions', 'Sofa with embroidered floral cushions', 1067),
    ('elys-dining-detail', 'Dining table detail with a carved figurine', 1067),
]
PHOTOS = [(n, a, 'Z' + ('L' if l else 'P')) for n, a, l in PHOTOS] + [(n, a, h) for n, a, h in ELYS_PHOTOS]
PH = {p[0]: p for p in PHOTOS}
def dims(kind):
    if kind == 'ZL': return 1280, 640, 1280, 720
    if kind == 'ZP': return 720, 400, 720, 1280
    return 1600, 800, 1600, kind

def img(name, sizes='(min-width: 900px) 50vw, 100vw', eager=False, cls='', alt=None):
    n, a, kind = PH[name]
    a = alt or a
    big, small, w, h = dims(kind)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ''
    return (f'<img{c} src="assets/img/{n.split("-")[0]}/{n}-{big}.webp" srcset="assets/img/{n.split("-")[0]}/{n}-{small}.webp {small}w, '
            f'assets/img/{n.split("-")[0]}/{n}-{big}.webp {big}w" sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(a)}" {load}>')

def gallery(names, wide=False):
    out = []
    if wide:
        for n in names:
            out.append(f'<button type="button" data-full="assets/img/{n.split("-")[0]}/{n}-1600.webp">{img(n, "(min-width: 900px) 33vw, 50vw")}</button>')
        return '<div class="gallery wide">' + ''.join(out) + '</div>'
    for n in names:
        land = PH[n][2] == 'ZL'
        full = f'assets/img/{n.split("-")[0]}/{n}-{1280 if land else 720}.webp'
        sizes = '(min-width: 1050px) 50vw, 100vw' if land else '(min-width: 1050px) 25vw, (min-width: 700px) 33vw, 50vw'
        out.append(f'<button type="button" class="{"land" if land and n != "zephyr-exterior-front" else ""}" data-full="{full}">{img(n, sizes)}</button>')
    return '<div class="gallery">' + ''.join(out) + '</div>'

# ---- Schema ----
ORG_ID = SITE + '#elys'
AMEN = lambda *xs: [{"@type": "LocationFeatureSpecification", "name": x, "value": True} for x in xs]
ZEPHYR = {
    "@type": "Accommodation", "@id": SITE + "zephyr-pool-villa-kuttikkanam.html#villa",
    "name": "Zephyr Pool Villa", "url": SITE + "zephyr-pool-villa-kuttikkanam.html",
    "description": "A private 3-bedroom pool villa in Kuttikkanam for up to 6 adults, booked as a whole villa, with a private pool and a bonfire pit near the pool.",
    "numberOfRooms": 3, "numberOfBedrooms": 3,
    "occupancy": {"@type": "QuantitativeValue", "maxValue": 6, "unitText": "adults"},
    "amenityFeature": AMEN("Private pool", "Bonfire pit near the pool", "Fully equipped kitchen", "Hill view", "Complimentary breakfast"),
    "image": SITE + "assets/img/zephyr/zephyr-exterior-hill-view-pool-1280.webp",
    "containedInPlace": {"@id": ORG_ID},
}
ELYS_V = {
    "@type": "Accommodation", "@id": SITE + "elys-luxury-villa-kuttikkanam.html#villa",
    "name": "Elys Luxury Villa", "url": SITE + "elys-luxury-villa-kuttikkanam.html",
    "description": "A luxury villa in Kuttikkanam, bookable with 2 or 3 bedrooms, for up to 6 adults (plus 2 extra beds), with a glass-covered deck, a small garden and an indoor bonfire with a chimney.",
    "numberOfRooms": 3, "numberOfBedrooms": 3,
    "occupancy": {"@type": "QuantitativeValue", "maxValue": 8, "unitText": "guests (6 adults plus 2 extra beds)"},
    "amenityFeature": AMEN("Small garden", "Glass-covered deck", "Indoor bonfire with chimney", "Hill view", "Complimentary breakfast"),
    "image": [SITE + "assets/img/elys/elys-luxury-villa-exterior-garden-1600.webp", SITE + "assets/img/elys/elys-living-room-1600.webp"],
    "containedInPlace": {"@id": ORG_ID},
}
BUSINESS = {
    "@context": "https://schema.org", "@type": "LodgingBusiness", "@id": ORG_ID,
    "name": NAME, "alternateName": ["Elys Luxury Villa", "Elys Kuttikkanam"],
    "url": SITE, "logo": SITE + "assets/img/logo/elys-logo.png", "slogan": "Elevated Living", "email": EMAIL, "telephone": GBP_TEL,
    "image": [SITE + "assets/img/og-elys-kuttikkanam.jpg", SITE + "assets/img/elys/elys-luxury-villa-exterior-garden-1600.webp"],
    "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
    "hasMap": MAP_LINK,
    "description": "Two private 3-bedroom villas in the Kuttikkanam hills: Elys Luxury Villa and Zephyr Pool Villa. Book one, or the full 6-bedroom estate.",
    "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": LOCALITY,
                "addressRegion": REGION, "postalCode": PIN, "addressCountry": "IN"},
    "contactPoint": [
        {"@type": "ContactPoint", "telephone": PHONE1_TEL, "contactType": "reservations", "availableLanguage": ["en", "ml"]},
        {"@type": "ContactPoint", "telephone": PHONE2_TEL, "contactType": "reservations", "availableLanguage": ["en", "ml"]},
    ],
    "amenityFeature": AMEN("Private pool (Zephyr Pool Villa)", "Garden", "Glass-covered deck (Elys)", "Bonfire", "Hill view", "Free parking", "Complimentary breakfast"),
    "priceRange": "₹14,000 to ₹25,000 per night, including GST",
    "numberOfRooms": 6,
    "sameAs": [IG, FB],
    "containsPlace": [ZEPHYR, ELYS_V],
}
def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'

def villa_ld(v):
    return ld({"@context": "https://schema.org", **v, "containedInPlace": {"@type": "LodgingBusiness", "@id": ORG_ID, "name": NAME, "telephone": GBP_TEL,
              "address": BUSINESS["address"]}})

# ---- Layout ----
def head(file, title, desc, extra='', crumb=None):
    if crumb: extra = ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': SITE + file}]}) + extra
    assert len(title) < 60, (title, len(title))
    assert len(desc) <= 155, (desc, len(desc))
    url = SITE + ('' if file == 'index.html' else file)
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="Website for ELYS, two private hill villas in Kuttikkanam, Kerala: a pool villa and a garden villa, bookable alone or together. Photo gallery, walkthrough video, local guide, policies and a WhatsApp enquiry form. Warm stone, wood and sage styling.">
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ELYS Kuttikkanam">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/img/og-elys-kuttikkanam.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:locale" content="en_IN">
<meta name="geo.region" content="IN-KL"><meta name="geo.placename" content="Kuttikkanam, Idukki, Kerala"><meta name="geo.position" content="{LAT};{LNG}">
<meta name="theme-color" content="#1d3833">
<link rel="icon" href="assets/img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/style.css">
{extra}
</head>
<body class="{'has-hero' if file in HERO_PAGES else 'no-hero'}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="bar">
<button class="menu-btn" aria-expanded="false" aria-controls="nav"><i></i><span>Menu</span></button>
<a class="logo" href="index.html"><img src="assets/img/logo/elys-logo-header.webp" width="380" height="376" alt="ELYS, Kuttikkanam"></a>
<a class="book" href="{WA_MAIN}"><span>Book now</span><i>{ARROW_SVG}</i></a>
</div>
<nav class="nav" id="nav" aria-label="Main"><div class="nav-in">
<ul><li><a href="index.html"{" aria-current=page" if file == "index.html" else ""}>Home</a></li>
{''.join(f'<li><a href="{h}"{" aria-current=page" if h == file else ""}>{t}</a></li>' for h, t in NAV)}
</ul>
<div class="nav-side">
<p class="label">Call or WhatsApp</p>
<p><a href="tel:{PHONE1_TEL}">{PHONE1}</a><br><a href="tel:{PHONE2_TEL}">{PHONE2}</a></p>
<p class="label">Email</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p class="label">Follow</p><p><a href="{IG}" rel="noopener" target="_blank">Instagram</a> · <a href="{FB}" rel="noopener" target="_blank">Facebook</a></p>
</div></div></nav>
</header>
<main id="main">
'''

FOOT = f'''</main>
<footer class="foot"><div class="wrap">
<div class="foot-top">
<a class="logo big" href="index.html"><img src="assets/img/logo/elys-logo.webp" width="500" height="500" alt="ELYS, Elevated Living, Kuttikkanam" loading="lazy"></a>
<p>Two private villas in the hills of Kuttikkanam.<br>Book one, or take the whole estate.</p>
<a class="btn btn-wa" href="{WA_MAIN}">{WA_SVG}Book on WhatsApp</a>
</div>
<div class="foot-grid">
<div><p class="label">Visit</p><p>{STREET},<br>{LOCALITY}, {DISTRICT},<br>{REGION} {PIN}</p><p><a href="{MAP_LINK}" rel="noopener" target="_blank">Directions</a></p></div>
<div><p class="label">Call or WhatsApp</p><ul>
<li><a href="tel:{PHONE1_TEL}">{PHONE1}</a></li>
<li><a href="tel:{PHONE2_TEL}">{PHONE2}</a></li>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
</ul>
<div class="social">
<a href="{IG}" aria-label="ELYS on Instagram" rel="noopener" target="_blank">{IG_SVG}</a>
<a href="{FB}" aria-label="ELYS on Facebook" rel="noopener" target="_blank">{FB_SVG}</a>
<a href="{WA_MAIN}" aria-label="WhatsApp ELYS">{WA_SVG}</a>
</div></div>
<div><p class="label">Stay</p><ul>
<li><a href="zephyr-pool-villa-kuttikkanam.html">Zephyr Pool Villa</a></li>
<li><a href="elys-luxury-villa-kuttikkanam.html">Elys Luxury Villa</a></li>
<li><a href="6-bedroom-villa-kuttikkanam.html">Full estate</a></li>
<li><a href="places-to-visit-in-kuttikkanam.html">Places to visit</a></li>
<li><a href="contact.html">Contact</a></li>
</ul></div>
<div><p class="label">Policies</p><ul>
<li><a href="privacy-policy.html">Privacy Policy</a></li>
<li><a href="terms-and-conditions.html">Terms &amp; Conditions</a></li>
<li><a href="refund-cancellation-policy.html">Refund &amp; Cancellation Policy</a></li>
</ul></div>
</div>
<div class="legal"><span>© <span id="year">2026</span> ELYS, Kuttikkanam. All rights reserved.</span><span>Developed &amp; maintained by <a href="https://www.wanderwave.in/" rel="noopener" target="_blank">WanderWave Consulting LLP</a></span></div>
</div></footer>
<a class="wa-float" href="{WA_MAIN}" aria-label="Chat with ELYS on WhatsApp">{WA_SVG}<span>WhatsApp us</span></a>
<script src="assets/js/main.js" defer></script>
</body>
</html>
'''

RULE = f'''<div class="rule">{INFO_SVG}<p><strong>One booking, one villa's facilities.</strong> Elys Luxury Villa and Zephyr Pool Villa are two separate 3-bedroom villas on the same property. Each booking includes the facilities of the booked villa only. Book both villas together to share everything, including the private pool.</p></div>'''

def cta(title, text, stay):
    return f'''<section class="sec cta">
<div class="cta-bg">{img('elys-luxury-villa-mist', '100vw', alt='')}</div>
<div class="wrap">
<p class="label">Book direct</p>
<h2>{title}</h2><p class="lead">{text}</p>
<div class="btns"><a class="btn btn-wa" href="{wa(stay)}">{WA_SVG}WhatsApp {PHONE1}</a><a class="btn btn-line" href="tel:{PHONE1_TEL}"><span>Call {PHONE1}</span><i>{ARROW_SVG}</i></a></div>
</div></section>'''

RATE_NOTE = 'Rates per night, including GST. Complimentary breakfast. Contact us directly for the best rates.'
def rates(rows, note=RATE_NOTE):
    return '<div class="rates"><p class="label">Rates</p><ul>' + ''.join(f'<li><span>{a}</span><b>{b}</b></li>' for a, b in rows) + f'</ul><p>{note}</p></div>'
R_ZEPHYR = [('Zephyr Pool Villa, whole villa (3 bedrooms)', '₹25,000')]
R_ELYS = [('Elys, 2 bedrooms', '₹14,000'), ('Elys, 3 bedrooms', '₹21,000'), ('Extra bed (up to 2)', '₹1,200')]
R_ESTATE = [('Full estate, 6 bedrooms (Zephyr + Elys 3 bedrooms)', '₹46,000'), ('Extra bed (up to 2)', '₹1,200')]

def stay_cards():
    return f'''<div class="stays">
<article class="stay"><div class="ph">{img('zephyr-pool-with-villa', '(min-width: 900px) 33vw, 100vw', alt='Private pool at Zephyr Pool Villa')}<span class="tag teal">New · opened December 2026</span></div>
<div class="body"><h3>Zephyr Pool Villa</h3><p>Your own pool in the hills. Three bedrooms, warm interiors, a bonfire pit under the stars.</p>
<ul><li>3 bedrooms · up to 6 adults</li><li>Private pool and bonfire pit</li><li>₹25,000 a night, breakfast included</li></ul>
<a class="btn btn-line" href="zephyr-pool-villa-kuttikkanam.html">See Zephyr</a></div></article>
<article class="stay"><div class="ph">{img('elys-luxury-villa-exterior-garden', '(min-width: 900px) 33vw, 100vw')}</div>
<div class="body"><h3>Elys Luxury Villa</h3><p>A calm luxury base with a glass-covered deck, a small garden and an indoor bonfire.</p>
<ul><li>2 or 3 bedrooms · up to 6 adults, plus 2 extra beds</li><li>Glass-covered deck, indoor bonfire</li><li>From ₹14,000 a night, breakfast included</li></ul>
<a class="btn btn-line" href="elys-luxury-villa-kuttikkanam.html">See Elys</a></div></article>
<article class="stay"><div class="ph">{img('zephyr-exterior-front', '(min-width: 900px) 33vw, 100vw', alt='The ELYS estate in Kuttikkanam')}<span class="tag">Direct booking only</span></div>
<div class="body"><h3>Full estate</h3><p>Six bedrooms, one private retreat, for reunions, celebrations and friends' trips.</p>
<ul><li>6 bedrooms · up to 12 adults (14 with extra beds)</li><li>Every facility shared, pool included</li><li>₹46,000 a night, breakfast included</li></ul>
<a class="btn btn-line" href="6-bedroom-villa-kuttikkanam.html">See the full estate</a></div></article>
</div>'''

PAGES = {}

# ---------------- Home ----------------
FAQ_PLACEHOLDER = '<!--FAQLD-->'
PAGES['index.html'] = head('index.html',
    'Private Pool Villa in Kuttikkanam | ELYS Luxury Villas',
    'Private pool villa and luxury villa in Kuttikkanam, Idukki, near Vagamon. 3BHK each, or book the 6-bedroom estate for groups. Book direct on WhatsApp.',
    ld(BUSINESS) + FAQ_PLACEHOLDER + '\n<link rel="preload" as="image" href="assets/img/zephyr/zephyr-exterior-hill-view-pool-1280.webp" imagesrcset="assets/img/zephyr/zephyr-exterior-hill-view-pool-640.webp 640w, assets/img/zephyr/zephyr-exterior-hill-view-pool-1280.webp 1280w" imagesizes="(min-width: 760px) 50vw, 100vw">\n<link rel="preload" as="image" href="assets/img/elys/elys-luxury-villa-exterior-garden-1600.webp" imagesrcset="assets/img/elys/elys-luxury-villa-exterior-garden-800.webp 800w, assets/img/elys/elys-luxury-villa-exterior-garden-1600.webp 1600w" imagesizes="(min-width: 760px) 50vw, 100vw">') + f'''
<section class="hero collage-hero">
<div class="collage">
<figure>{img('zephyr-exterior-hill-view-pool', '(min-width: 760px) 50vw, 100vw', eager=True)}<figcaption>Zephyr Pool Villa</figcaption></figure>
<figure>{img('elys-luxury-villa-exterior-garden', '(min-width: 760px) 50vw, 100vw', eager=True)}<figcaption>Elys Luxury Villa</figcaption></figure>
</div>
<div class="wrap hero-in">
<p class="label">Two private villas · Kuttikkanam, Peermade, Idukki</p>
<h1>Private pool villa &amp; luxury villa in Kuttikkanam</h1>
<p class="hero-sub">Zephyr with its own pool, Elys with its glass-covered deck, or the whole 6-bedroom estate.</p>
<div class="btns"><a class="btn btn-wa" href="{wa()}">{WA_SVG}Book on WhatsApp</a><a class="btn btn-light" href="#stay"><span>Three ways to stay</span><i>{ARROW_SVG}</i></a></div>
</div>
</section>

<section class="sec note"><div class="wrap note-grid">
{img('elys-bedside-lamp', '(min-width: 900px) 22vw, 50vw', cls='note-img')}
<div class="note-txt">
<p class="label">Welcome to ELYS</p>
<h2>Mist in the morning. <em>Warm lights</em> at night.</h2>
<p>ELYS is a pair of private villas at about 3,500 feet in Kuttikkanam, the quiet hill town between Vagamon and Thekkady.</p>
<p>Cool air, slow mornings and long views over the hills. Stone, wood and soft beds inside. No crowds and no resort noise, just your own house in the hills.</p>
<p>Choose Zephyr, a 3BHK private pool villa, or Elys, a luxury villa you can book with 2 or 3 bedrooms. Families and couples book one villa; bigger groups take both as a 6-bedroom villa with a pool. Vagamon, Peermade and Thekkady are all an easy drive away.</p>
<p class="sign">With a warm welcome,<br><em>ELYS, Kuttikkanam</em></p>
<a class="btn btn-line" href="#stay"><span>Plan your stay</span><i>{ARROW_SVG}</i></a>
</div>
{img('zephyr-pool', '(min-width: 900px) 22vw, 50vw', cls='note-img')}
</div></section>

<div id="stay"></div>
<section class="chapter"><div class="wrap ch-grid">
<div class="ch-txt">
<p class="label">01 — Zephyr Pool Villa</p>
<h2>A private pool villa <em>in the hills.</em></h2>
<p>Three bedrooms, warm interiors and a bonfire pit under the stars. A turquoise mosaic pool that is yours alone.</p>
<ul class="ticks"><li>3 bedrooms · up to 6 adults</li><li>Private pool and bonfire pit</li><li>₹25,000 a night · breakfast included</li></ul>
<a class="btn btn-line" href="zephyr-pool-villa-kuttikkanam.html"><span>Discover Zephyr</span><i>{ARROW_SVG}</i></a>
</div>
<div class="ch-img">{img('zephyr-pool-with-villa', '(min-width: 900px) 45vw, 100vw')}</div>
</div></section>

<section class="chapter alt"><div class="wrap ch-grid rev">
<div class="ch-txt">
<p class="label">02 — Elys Luxury Villa</p>
<h2>A luxury villa with a deck <em>and indoor bonfire.</em></h2>
<p>Wood-panelled rooms, a glass-covered deck for long meals in any weather, a small garden to sit out in, and an indoor bonfire with a chimney.</p>
<ul class="ticks"><li>2 or 3 bedrooms · up to 6 adults, plus 2 extra beds</li><li>Glass-covered deck, indoor bonfire</li><li>From ₹14,000 a night · breakfast included</li></ul>
<a class="btn btn-line" href="elys-luxury-villa-kuttikkanam.html"><span>Discover Elys</span><i>{ARROW_SVG}</i></a>
</div>
<div class="ch-img">{img('elys-luxury-villa-dusk', '(min-width: 900px) 45vw, 100vw')}</div>
</div></section>

<section class="chapter"><div class="wrap ch-grid">
<div class="ch-txt">
<p class="label">03 — The full estate</p>
<h2>A 6-bedroom villa <em>for groups.</em></h2>
<p>Take both villas for reunions, celebrations and friends' trips. Every facility is shared, the pool included.</p>
<ul class="ticks"><li>6 bedrooms · up to 12 adults (14 with extra beds)</li><li>Pool, garden, deck and bonfires</li><li>₹46,000 a night · direct booking only</li></ul>
<a class="btn btn-line" href="6-bedroom-villa-kuttikkanam.html"><span>See the full estate</span><i>{ARROW_SVG}</i></a>
</div>
<div class="ch-img">{img('elys-living-room', '(min-width: 900px) 45vw, 100vw')}</div>
</div></section>

<section class="chapter alt"><div class="wrap ch-grid rev">
<div class="ch-txt">
<p class="label">04 — Kuttikkanam</p>
<h2>Places to visit <em>in Kuttikkanam.</em></h2>
<p>Eagle Rock at Parunthumpara, the pine forest and old royal summer homes are a short drive away. Vagamon and Thekkady make easy day trips.</p>
<a class="btn btn-line" href="places-to-visit-in-kuttikkanam.html"><span>Read the guide</span><i>{ARROW_SVG}</i></a>
</div>
<div class="ch-img">{img('elys-luxury-villa-aerial-hills', '(min-width: 900px) 45vw, 100vw')}</div>
</div></section>

<section class="band">
{img('zephyr-terrace-bonfire-pit-hill-view', '100vw', alt='Bonfire pit by the pool at Zephyr, looking out over the Kuttikkanam hills')}
<div class="wrap band-in"><h2>Not a resort. Just the quiet of <em>your own house</em> in the hills.</h2></div>
</section>

<section class="sec"><div class="wrap">
<div class="sec-head"><p class="label">One booking, one villa</p><h2>How the <em>two villas</em> work</h2></div>
{RULE}
</div></section>

<section class="sec stone"><div class="wrap">
<div class="sec-head"><p class="label">Inside the villas</p><h2>Warm wood at Elys. <em>Stone and sage</em> at Zephyr.</h2></div>
<div class="teaser">
{img('elys-living-room-wood-wall', '(min-width: 800px) 25vw, 50vw')}
{img('zephyr-living-room-wood-ceiling', '(min-width: 800px) 25vw, 50vw')}
{img('elys-bedroom-bay-window', '(min-width: 800px) 25vw, 50vw')}
{img('zephyr-kitchen-island', '(min-width: 800px) 25vw, 50vw')}
</div>
<div class="btns"><a class="btn btn-dark" href="elys-luxury-villa-kuttikkanam.html#gallery"><span>Elys photos</span><i>{ARROW_SVG}</i></a><a class="btn btn-dark" href="zephyr-pool-villa-kuttikkanam.html#gallery"><span>Zephyr photos and walkthrough</span><i>{ARROW_SVG}</i></a></div>
</div></section>

<section class="sec"><div class="wrap faq-grid">
<div><p class="label">Good to know</p><h2>Before you <em>arrive.</em></h2><p>Anything else? Ask us on <a href="{WA_MAIN}">WhatsApp</a>.</p></div>
<div class="faq">
<details><summary>Can guests in one villa use the other villa's pool or garden?</summary><p>No. Each booking includes the facilities of the booked villa only. The private pool is for Zephyr Pool Villa and full-estate guests.</p></details>
<details><summary>How many guests can stay?</summary><p>Zephyr sleeps 6 adults. Elys sleeps 6 adults, with 2 extra beds at ₹1,200 each per night. The full estate takes up to 12 adults, or 14 with the extra beds.</p></details>
<details><summary>What are the rates?</summary><p>Per night, including GST: Zephyr Pool Villa ₹25,000; Elys Luxury Villa ₹14,000 for 2 bedrooms or ₹21,000 for 3 bedrooms; the full 6-bedroom estate ₹46,000. Breakfast is complimentary, and extra beds at Elys are ₹1,200 each.</p></details>
<details><summary>How do I book?</summary><p>Message or call us on {PHONE1} or {PHONE2}. Contact us directly for the best rates. Elys is also listed on MakeMyTrip, Goibibo, Booking.com and Expedia, and Zephyr is being added. Full-estate stays are direct only.</p></details>
<details><summary>Which rooms will we get?</summary><p>Both villas are on two floors, with bedrooms on each floor, and you can choose your favourite rooms. Elys can be booked with 2 or 3 bedrooms; Zephyr is booked as a whole villa.</p></details>
<details><summary>Is there staff at the villas?</summary><p>Yes. One resident manager looks after both villas, with daytime housekeeping staff and a gardener, and your host is a call away.</p></details>
<details><summary>Where exactly are the villas?</summary><p>Opposite Marian Institute of Management in Kuttikkanam. Elys and Zephyr are on opposite sides of the road, facing each other.</p></details>
<details><summary>What is the cancellation policy?</summary><p>Full refund if you cancel more than 10 days before check-in. Cancel 3 to 10 days before and you get a credit voucher for the advance paid, valid for one year. Less than 3 days: no refund. See the <a href="refund-cancellation-policy.html">full policy</a>.</p></details>
<details><summary>Is ELYS near Vagamon and Thekkady?</summary><p>Yes. ELYS is in Kuttikkanam, about 25 km (an hour) from Vagamon and about 35 km from Thekkady, with Peermade 4 km away. Many guests use the villas as a base for day trips.</p></details>
<details><summary>Which villa has the private pool?</summary><p>Zephyr Pool Villa has the private pool, for Zephyr guests only. Elys Luxury Villa has a glass-covered deck, a small garden and an indoor bonfire instead. Book the full 6-bedroom estate and everyone shares the pool.</p></details>
<details><summary>How do I get there?</summary><p>Kuttikkanam is about 75 km from Kottayam and 140 to 150 km from Kochi, on the Kottayam–Kumily road. See <a href="places-to-visit-in-kuttikkanam.html#how-to-reach">how to reach</a>.</p></details>
</div>
</div></section>

{cta('The hills are <em>waiting.</em>', 'Message us with your dates and number of guests. Contact us directly for the best rates.', 'a stay at ELYS')}
''' + FOOT

_qa = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', PAGES['index.html'])
PAGES['index.html'] = PAGES['index.html'].replace(FAQ_PLACEHOLDER, ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
    {'@type': 'Question', 'name': html.unescape(q), 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub(r'<[^>]+>', '', a))}} for q, a in _qa]}))
# ---------------- Zephyr ----------------
GAL_ORDER = [p[0] for p in PHOTOS if p[0].startswith('zephyr-')]
PAGES['zephyr-pool-villa-kuttikkanam.html'] = head('zephyr-pool-villa-kuttikkanam.html',
    'Zephyr Private Pool Villa in Kuttikkanam | 3BHK | ELYS',
    'Zephyr is a new 3BHK private pool villa in Kuttikkanam, near Vagamon and Thekkady, with a bonfire pit and hill views for 6 adults. Book direct on WhatsApp.',
    villa_ld(ZEPHYR), crumb='Zephyr Pool Villa') + f'''
<section class="hero short">
{img('zephyr-exterior-hill-view-pool', '100vw', eager=True)}
<div class="wrap">
<p class="label">New 3BHK pool villa · opened December 2026</p>
<h1>Zephyr, a private pool villa in Kuttikkanam</h1>
<p>Your own pool in the hills. Three bedrooms, warm interiors, a bonfire pit under the stars.</p>
<div class="btns"><a class="btn btn-wa" href="{wa('Zephyr Pool Villa')}">{WA_SVG}Check dates on WhatsApp</a><a class="btn btn-light" href="#gallery">Photos and video</a></div>
</div>
</section>

<section class="sec zephyr"><div class="wrap">
<p class="crumb"><a href="index.html">Home</a> / Zephyr Pool Villa</p>
<div class="facts">
<div><b>3</b><span>bedrooms, whole villa</span></div>
<div><b>6</b><span>adults</span></div>
<div><b>Private</b><span>mosaic pool</span></div>
<div><b>₹25K</b><span>per night, breakfast included</span></div>
</div>
<div class="split">
<div>
<h2>A 3BHK villa with a private pool <em>in the Idukki hills</em></h2>
<p>Zephyr is the newest villa at ELYS. Its turquoise mosaic pool sits in front of the house, with the hills of Kuttikkanam rising behind it.</p>
<p>Inside, natural stone walls and vaulted wood-panelled ceilings meet a sage-green kitchen, a curved lounge sofa and three calm bedrooms. On cool evenings, light the bonfire pit in the open area by the pool and watch the mist settle over the valley.</p>
<p>Zephyr is always booked as a whole villa, with all three bedrooms. Breakfast is complimentary with every stay. It's built for families and small groups of up to six adults who want space, privacy and a pool of their own, in a quiet corner of Kuttikkanam within an hour of Vagamon and Thekkady.</p>
</div>
{img('zephyr-pool-with-villa', '(min-width: 860px) 45vw, 100vw')}
</div>
{RULE}
</div></section>

<section class="sec stone"><div class="wrap">
<div class="sec-head"><h2>What's in <em>the villa</em></h2></div>
<div class="hl">
<div><h3>Private pool</h3><p>For Zephyr guests only, or for everyone when you book the full estate.</p></div>
<div><h3>Bonfire pit</h3><p>In the open area near the pool, with a bench and a view of the hills.</p></div>
<div><h3>Three bedrooms</h3><p>One with a vaulted wood ceiling, one with a stone feature wall, one with its own sitting area.</p></div>
<div><h3>Open-plan living</h3><p>Lounge, dining table and kitchen flow together, with a wood-ceilinged living room.</p></div>
<div><h3>Sage-green kitchen</h3><p>Island counter, hob and plenty of space to cook together.</p></div>
<div><h3>Garden seating</h3><p>A pergola corner for morning tea in the cool air.</p></div>
<div><h3>Two floors</h3><p>Bedrooms on both floors, so you can choose your favourite rooms.</p></div>
<div><h3>Staff on site</h3><p>One resident manager looks after both villas, with daytime housekeeping staff and a gardener.</p></div>
<div><h3>Personal hospitality</h3><p>A private villa with a host a call away, not a busy resort.</p></div>
</div>
</div></section>

<section class="sec" id="gallery"><div class="wrap">
<div class="sec-head"><h2>Photo <em>gallery</em></h2><p class="lead">Tap any photo to see it larger.</p></div>
{gallery(GAL_ORDER)}
</div></section>

<section class="sec dark" id="video"><div class="wrap split">
<div>
<h2>Walk through <em>Zephyr</em></h2>
<p>A short look around the living room, kitchen, bedrooms and bathrooms. The full walkthrough runs 2 minutes 36 seconds.</p>
<p>Want to see something specific? Ask us on WhatsApp and we'll send more photos or a video call.</p>
<div class="btns"><a class="btn btn-wa" href="{wa('Zephyr Pool Villa')}">{WA_SVG}WhatsApp us</a></div>
</div>
<div class="video-box" data-full="assets/video/zephyr-walkthrough.mp4">
<video autoplay muted loop playsinline preload="metadata" poster="assets/video/zephyr-walkthrough-poster.webp" aria-label="Walkthrough of Zephyr Pool Villa interiors">
<source src="assets/video/zephyr-walkthrough-loop.mp4" type="video/mp4"></video>
<button class="btn btn-dark play" type="button">▶ Play full walkthrough</button>
</div>
</div></section>

<section class="sec"><div class="wrap prose">
<h2>Rates and <em>booking</em></h2>
{rates(R_ZEPHYR)}
<p><strong>Direct:</strong> WhatsApp or call <a href="{WA_MAIN}">{PHONE1}</a>, or call <a href="tel:{PHONE2_TEL}">{PHONE2}</a>. Tell us your dates and number of guests and we'll confirm availability.</p>
<p><strong>Travel sites:</strong> Zephyr is being added to our listings on MakeMyTrip, Goibibo, Booking.com and Expedia. Until it appears there, book direct.</p>
<p>Coming with a bigger group? Take both villas as the <a href="6-bedroom-villa-kuttikkanam.html">full estate</a>, with six bedrooms and the pool shared by everyone.</p>
</div></section>

{cta('Your own pool <em>in the hills</em>', 'Send your dates and we will confirm Zephyr for you.', 'Zephyr Pool Villa')}
''' + FOOT

# ---------------- Elys ----------------
PAGES['elys-luxury-villa-kuttikkanam.html'] = head('elys-luxury-villa-kuttikkanam.html',
    'Elys Luxury Villa Kuttikkanam | 2 & 3 Bedroom Villa',
    'Elys Luxury Villa in Kuttikkanam: 2 or 3 bedrooms, a glass-covered deck, small garden and indoor bonfire. From ₹14,000 with breakfast. Book direct.',
    villa_ld(ELYS_V), crumb='Elys Luxury Villa') + f'''
<section class="hero short">
{img('elys-luxury-villa-exterior-garden', '100vw', eager=True)}
<div class="wrap">
<p class="label">The original ELYS villa</p>
<h1>Elys Luxury Villa, a 2 or 3 bedroom villa in Kuttikkanam</h1>
<p>A calm luxury base with a glass-covered deck, a small garden and an indoor bonfire.</p>
<div class="btns"><a class="btn btn-wa" href="{wa('Elys Luxury Villa')}">{WA_SVG}Check dates on WhatsApp</a><a class="btn btn-light" href="#gallery">See the photos</a></div>
</div>
</section>

<section class="sec" id="details"><div class="wrap">
<p class="crumb"><a href="index.html">Home</a> / Elys Luxury Villa</p>
<div class="facts">
<div><b>2–3</b><span>bedrooms, your choice</span></div>
<div><b>6</b><span>adults</span></div>
<div><b>+2</b><span>extra beds, ₹1,200 each per night</span></div>
<div><b>₹14K</b><span>from, per night, breakfast included</span></div>
</div>
<div class="split">
<div>
<h2>A luxury villa with a garden <em>in Kuttikkanam</em></h2>
<p>Elys is a peaceful hill retreat in the misty Western Ghats, with sweeping views over plantations and valleys. It's the villa that started ELYS, and guests come back for its quiet.</p>
<p>Inside, it's all warmth: wood-panelled walls, deep sofas, soft lamps and bedrooms with bay windows looking out to the garden.</p>
<p>Spend the day on the glass-covered deck with a book, eat dinner looking out at the hills, and gather round the indoor bonfire as the air cools. It suits families, couples travelling together and small groups of friends.</p>
<p>Elys sleeps six adults in three bedrooms. Smaller party? Book it as a 2-bedroom stay for less. Two extra beds can be added at ₹1,200 each per night, so up to eight guests can stay. Breakfast is complimentary.</p>
</div>
{img('elys-luxury-villa-dusk', '(min-width: 860px) 45vw, 100vw', cls='wide')}
</div>
{RULE}
</div></section>

<section class="sec stone"><div class="wrap">
<div class="sec-head"><h2>What's at <em>Elys</em></h2></div>
<div class="hl">
<div><h3>Glass-covered deck</h3><p>Relax and dine with views of the hills, sheltered from mist and rain.</p></div>
<div><h3>Indoor bonfire</h3><p>A bonfire inside, with a chimney, for warm evenings on cool Kuttikkanam nights.</p></div>
<div><h3>Small garden</h3><p>A green sit-out to enjoy the fresh air and the view.</p></div>
<div><h3>2 or 3 bedrooms</h3><p>Book two bedrooms or all three. Room for six adults, with two extra beds on request.</p></div>
<div><h3>Two floors</h3><p>Bedrooms on both floors, so you can choose your favourite rooms.</p></div>
<div><h3>Staff on site</h3><p>One resident manager looks after both villas, with daytime housekeeping staff and a gardener.</p></div>
<div><h3>Near Vagamon and Thekkady</h3><p>About 25 km to Vagamon and 35 km to Thekkady.</p></div>
<div><h3>Personal hospitality</h3><p>A private villa with a host a call away, not a busy resort.</p></div>
</div>
<p style="margin-top:28px">The pool belongs to Zephyr Pool Villa. To use it, book Zephyr or the <a href="6-bedroom-villa-kuttikkanam.html">full estate</a>.</p>
</div></section>

<section class="sec" id="gallery"><div class="wrap">
<div class="sec-head"><h2>Photo <em>gallery</em></h2><p class="lead">Tap any photo to see it larger.</p></div>
{gallery([p[0] for p in ELYS_PHOTOS], wide=True)}
</div></section>

<section class="sec dark"><div class="wrap split rev">
<div>
<h2>Mist on the lawn, <em>tea on the hills</em></h2>
<p>Elys sits among tea-covered slopes, with the Kuttikkanam hills on the skyline. On many mornings the mist drifts right up to the garden fence.</p>
<div class="btns"><a class="btn btn-light" href="places-to-visit-in-kuttikkanam.html">Explore Kuttikkanam</a></div>
</div>
{img('elys-luxury-villa-mist', '(min-width: 860px) 45vw, 100vw', cls='wide')}
</div></section>

<section class="sec"><div class="wrap prose">
<h2>Rates and <em>booking</em></h2>
{rates(R_ELYS)}
<p><strong>Direct:</strong> WhatsApp or call <a href="{WA_MAIN}">{PHONE1}</a>, or call <a href="tel:{PHONE2_TEL}">{PHONE2}</a>.</p>
<p><strong>Travel sites:</strong> Elys Luxury Villa is listed on MakeMyTrip, Goibibo, Booking.com and Expedia.</p>
</div></section>

{cta('Slow days, <em>bonfire nights</em>', 'Send your dates and number of guests, and tell us if you need the extra beds.', 'Elys Luxury Villa')}
''' + FOOT

# ---------------- Full estate ----------------
PAGES['6-bedroom-villa-kuttikkanam.html'] = head('6-bedroom-villa-kuttikkanam.html',
    '6 Bedroom Villa with Pool in Kuttikkanam | ELYS Estate',
    'Book both ELYS villas as one 6-bedroom private estate in Kuttikkanam with pool, garden and bonfire, for 12 adults (14 with extra beds). Direct booking.', crumb='Full estate') + f'''
<section class="hero short">
{img('zephyr-exterior-front', '100vw', eager=True, alt='The ELYS estate with stone facades and black tiled gables')}
<div class="wrap">
<p class="label">Direct booking only</p>
<h1>6-bedroom villa with private pool in Kuttikkanam</h1>
<p>Both ELYS villas as one private estate, for family reunions, celebrations and group trips.</p>
<div class="btns"><a class="btn btn-wa" href="{wa('the full ELYS estate (both villas)')}">{WA_SVG}Enquire on WhatsApp</a></div>
</div>
</section>

<section class="sec"><div class="wrap">
<p class="crumb"><a href="index.html">Home</a> / Full estate</p>
<div class="facts">
<div><b>2</b><span>villas</span></div>
<div><b>6</b><span>bedrooms</span></div>
<div><b>12–14</b><span>guests (14 with extra beds)</span></div>
<div><b>₹46K</b><span>per night, breakfast included</span></div>
</div>
<div class="split">
<div>
<h2>A villa for large groups <em>in Kuttikkanam</em></h2>
<p>Take Elys Luxury Villa and Zephyr Pool Villa together and the whole property is yours. Two houses on opposite sides of the road, opposite Marian Institute of Management, three bedrooms each, so everyone has room to spread out.</p>
<p>Gather by the private pool, share long meals on the Elys deck, and end the night around the bonfire. It's ideal for family reunions, birthdays and anniversaries, friends' trips and small celebrations.</p>
<p>Full-estate stays are booked directly with us, by WhatsApp or phone. They're not available on travel sites.</p>
</div>
{img('zephyr-pool', '(min-width: 860px) 45vw, 100vw', cls='wide', alt='The private pool, shared by all guests on a full-estate booking')}
</div>
</div></section>

<section class="sec stone"><div class="wrap">
<div class="sec-head"><p class="label">Made for groups</p><h2>Who books <em>the whole estate</em></h2></div>
<div class="hl">
<div><h3>Family reunions</h3><p>Grandparents, parents and cousins under one roof, with two living rooms so nobody feels crowded.</p></div>
<div><h3>Birthdays and anniversaries</h3><p>Dinner on the Elys deck, cake by the bonfire, and a slow breakfast the next morning.</p></div>
<div><h3>Friends' weekends</h3><p>Pool afternoons, card games by the fire and day trips to Vagamon or Parunthumpara.</p></div>
<div><h3>Two families together</h3><p>Each family gets its own villa and bedrooms, then everyone meets at the pool and the bonfire.</p></div>
<div><h3>Small team retreats</h3><p>Quiet rooms to think and work, and evenings that bring a team together, away from the city.</p></div>
<div><h3>Long weekends from Kochi</h3><p>About four hours away, so a Friday drive gets you two full days in the hills.</p></div>
</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="sec-head"><p class="label">Who sleeps where</p><h2>Two villas, <em>across the road</em></h2></div>
<div class="split">
<div class="prose">
<p><strong><a href="zephyr-pool-villa-kuttikkanam.html">Zephyr Pool Villa</a>:</strong> three bedrooms for six adults, an open-plan living room and kitchen, the private pool and a bonfire pit in the open area near the pool.</p>
<p><strong><a href="elys-luxury-villa-kuttikkanam.html">Elys Luxury Villa</a>:</strong> three bedrooms for six adults, plus two extra beds at ₹1,200 each, a wood-panelled living room, a glass-covered deck for long meals, a small garden and an indoor bonfire with a chimney.</p>
<p>The villas face each other across the road, opposite Marian Institute of Management. Both are on two floors with bedrooms on each floor, so guests can choose their favourite rooms.</p>
<p>Together that's six bedrooms for twelve adults, or fourteen guests with the extra beds. With a full-estate booking, every facility is shared: the pool, garden, deck and both bonfire spots.</p>
</div>
{img('elys-living-room', '(min-width: 860px) 45vw, 100vw')}
</div>
</div></section>

<section class="sec dark"><div class="wrap">
<div class="sec-head"><p class="label">A sample weekend</p><h2>Two days <em>at the estate</em></h2></div>
<div class="route">
<div><h3>Day 1</h3><b>Arrive and settle in</b><p>Check in after the drive up the Kottayam–Kumily road. Spend the afternoon by the pool, then gather on the Elys deck for dinner and light the bonfire as the mist comes in.</p></div>
<div><h3>Day 2</h3><b>Explore Kuttikkanam</b><p>Complimentary breakfast, then the pine forest, Parunthumpara (Eagle Rock) and Valanjanganam Waterfall. Back for a swim before sunset and a second bonfire night.</p></div>
<div><h3>Day 3</h3><b>Slow morning</b><p>A long breakfast in the garden, one more swim, and photos in the garden before you head home, or on to Thekkady or Vagamon.</p></div>
</div>
<p style="margin-top:28px">More ideas are in our guide to <a href="places-to-visit-in-kuttikkanam.html">places to visit in Kuttikkanam</a>.</p>
</div></section>

<section class="sec"><div class="wrap split">
<div class="prose">
<h2>Full-estate <em>rates</em></h2>
<p>The full estate is booked directly with us only. Send your dates, the occasion and how many are coming, and we'll confirm availability on WhatsApp.</p>
<div class="btns"><a class="btn btn-wa" href="{wa('the full ELYS estate (both villas)')}">{WA_SVG}Check dates on WhatsApp</a></div>
</div>
{rates(R_ESTATE)}
</div></section>

<section class="sec stone"><div class="wrap">
<div class="sec-head"><h2>Compare the <em>three ways</em> to stay</h2></div>
<table class="cmp stack">
<thead><tr><th scope="col">Stay</th><th scope="col">Rate per night</th><th scope="col">Bedrooms</th><th scope="col">Guests</th><th scope="col">Facilities you can use</th><th scope="col">How to book</th></tr></thead>
<tbody>
<tr><th scope="row"><a href="zephyr-pool-villa-kuttikkanam.html">Zephyr Pool Villa</a></th><td data-l="Rate">₹25,000</td><td data-l="Bedrooms">3</td><td data-l="Guests">Up to 6 adults (whole villa only)</td><td data-l="Facilities">Private pool, bonfire pit</td><td data-l="Book">Direct, or travel sites once listed</td></tr>
<tr><th scope="row"><a href="elys-luxury-villa-kuttikkanam.html">Elys Luxury Villa</a></th><td data-l="Rate">₹14,000 (2 bedrooms) or ₹21,000 (3 bedrooms)</td><td data-l="Bedrooms">2 or 3</td><td data-l="Guests">6 adults, plus 2 extra beds at ₹1,200 each per night</td><td data-l="Facilities">Garden, deck, bonfire</td><td data-l="Book">Direct, or MakeMyTrip, Goibibo, Booking.com, Expedia</td></tr>
<tr><th scope="row">Full estate</th><td data-l="Rate">₹46,000</td><td data-l="Bedrooms">6</td><td data-l="Guests">Up to 12 adults, 14 with extra beds</td><td data-l="Facilities">Everything: pool, garden, deck, bonfire</td><td data-l="Book">Direct only, by WhatsApp or phone</td></tr>
</tbody>
</table>
<p style="margin:14px 0 0">All rates include GST and complimentary breakfast.</p>
{RULE}
</div></section>

{cta('Bring <em>everyone</em>', 'Tell us the occasion, your dates and how many are coming.', 'the full ELYS estate (both villas)')}
''' + FOOT


# Photos of places, from Wikimedia Commons (free licences, credited on the card)
LIC = {'CC BY-SA 4.0': 'https://creativecommons.org/licenses/by-sa/4.0/', 'CC BY-SA 3.0': 'https://creativecommons.org/licenses/by-sa/3.0/',
       'CC BY-SA 2.0': 'https://creativecommons.org/licenses/by-sa/2.0/', 'CC BY 3.0': 'https://creativecommons.org/licenses/by/3.0/', 'Public domain': ''}
PLACE_PHOTOS = {  # place name: (slug, commons file, author, licence, alt)
    'Ammachikkottaram Palace': ('ammachikkottaram', 'Ammachikkottaram kuttikkanam Peerumedu Idukki kerala 01.jpg', 'Vijayanrajapuram', 'CC BY-SA 4.0', 'Ammachikkottaram Palace, Kuttikkanam'),
    'Valanjanganam Waterfall': ('valanjanganam', 'Valanjanganam Falls in August 2010.jpg', 'Rinianna', 'CC BY-SA 4.0', 'Valanjanganam Waterfall near Kuttikkanam'),
    'Parunthumpara (Eagle Rock)': ('parunthumpara', 'Parunthumpara 2.JPG', 'Praveenp', 'CC BY-SA 4.0', 'View from Parunthumpara (Eagle Rock) near Peermade'),
    'Pine Forest, Kuttikkanam': ('pine-forest', 'Pine Forest, Kuttikkanam.JPG', 'Vi1618', 'Public domain', 'Misty pine forest in Kuttikkanam'),
    'Peermade (Peerumedu)': ('peermade', 'Tea plantation in Peermade - panoramio.jpg', 'Jaseem Hamza', 'CC BY 3.0', 'Tea plantation in Peermade'),
    'Vagamon': ('vagamon', 'Vagamon Hills - വാഗമൺ കുന്നുകൾ 01.jpg', 'Shijan Kaakkara', 'CC BY-SA 4.0', 'Green hills of Vagamon'),
    'Thekkady': ('thekkady', 'Periyar Lake 01.jpg', 'SDDEY', 'CC BY-SA 4.0', 'Periyar Lake at Thekkady'),
}
def place_card(n, d, t):
    ph = ''
    if n in PLACE_PHOTOS:
        slug, f, author, lic, alt = PLACE_PHOTOS[n]
        base = f'assets/img/places/{slug}'
        dims = json.load(open(os.path.join(HERE, 'place-dims.json')))
        if slug in dims and os.path.exists(os.path.join(OUT, base + '-480.webp')):
            w, h = dims[slug]
            big = os.path.exists(os.path.join(OUT, base + '-960.webp'))
            src = f'{base}-{960 if big else 480}.webp'
            srcset = f'{base}-480.webp 480w' + (f', {base}-960.webp 960w' if big else '')
            page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(f.replace(' ', '_'))
            lic_html = f'<a href="{LIC[lic]}" rel="license noopener" target="_blank">{lic}</a>' if LIC[lic] else lic
            ph = (f'<figure class="place-ph"><img src="{src}" srcset="{srcset}" sizes="(min-width: 760px) 45vw, 100vw" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async">'
                  f'<figcaption>Photo: <a href="{page}" rel="noopener" target="_blank">{html.escape(author)}</a>, {lic_html}, via Wikimedia Commons (cropped)</figcaption></figure>')
    return f'<article class="place">{ph}<h3>{n}</h3><p class="dist">{d}</p><p>{t}</p></article>'

# ---------------- Guide ----------------
PLACES = [
    ('Ammachikkottaram Palace', 'Near Kuttikkanam', 'The old summer residence of the Travancore royal family. A historic site with a glimpse of the region\'s cultural heritage, perfect for a peaceful day out. The palace is privately owned, so it is mostly seen from outside.'),
    ('Valanjanganam Waterfall', 'On the Kottayam–Kumily road, a short drive away', 'A captivating waterfall nestled in greenery beside the highway, at its fullest during and after the monsoon. A serene, refreshing stop on the way up or down.'),
    ('Parunthumpara (Eagle Rock)', 'About 10 km, past Peermade', 'Known as "Eagle Rock", this wide rock sheet offers sweeping panoramic views of green valleys. Go for sunrise or sunset, when the light is softest.'),
    ('Pine Forest, Kuttikkanam', 'Close to Kuttikkanam town', 'An offbeat stretch of tall pines on a hilltop, quiet and cool, and the perfect spot to walk and reconnect with nature.'),
    ('Madammakulam (Mathamakulam)', 'About 2 km from Kuttikkanam junction', 'A serene pool fed by a small waterfall and surrounded by rocks and forest, ideal for relaxation and family outings.'),
    ('St. George\'s CSI Church, Pallikkunnu', 'Near Kuttikkanam', 'A historic church from the 1860s with teakwood beams and a planters\' cemetery. A place of architectural beauty and spiritual calm.'),
    ('Peermade (Peerumedu)', 'About 4 km', 'A charming hill station of rolling tea estates, misty hills and cool breezes. Once a summer retreat of the Travancore royals, it keeps its old-world charm.'),
    ('Vagamon', 'About 25 km', 'Rolling meadows, pine forest and gentle hills, perfect for nature lovers, paragliding fans and a relaxed day trip.'),
    ('Thekkady', 'About 35 km', 'Home to Periyar Tiger Reserve, with boat rides on the lake, spice gardens and nature walks. An easy day trip for wildlife lovers.'),
]
PAGES['places-to-visit-in-kuttikkanam.html'] = head('places-to-visit-in-kuttikkanam.html',
    'Places to Visit in Kuttikkanam & Nearby | ELYS Guide',
    'Places to visit in Kuttikkanam: Parunthumpara, Ammachikkottaram Palace, the pine forest, waterfalls, Vagamon and Thekkady, plus how to reach from Kochi.', crumb='Places to visit') + f'''
<section class="hero short">
{img('zephyr-exterior-hill-view-pool', '100vw', eager=True, alt='The hills around Kuttikkanam seen from ELYS')}
<div class="wrap">
<p class="label">Kuttikkanam travel guide</p>
<h1>Places to visit in Kuttikkanam</h1>
<p>Palaces, pine forests, waterfalls and viewpoints, all within an easy drive of ELYS.</p>
</div>
</section>

<section class="sec"><div class="wrap">
<p class="crumb"><a href="index.html">Home</a> / Places to visit</p>
<div class="prose">
<h2>About <em>Kuttikkanam</em></h2>
<p>Kuttikkanam is a small hill station in Peermade, Idukki district, at about 3,500 feet in the Western Ghats. Days are cool, evenings are cold enough for a bonfire, and mist rolls across the tea estates on many mornings. It sits on the Kottayam–Kumily road, so Vagamon and Thekkady are both easy day trips.</p>
</div>
</div></section>

<section class="sec stone"><div class="wrap">
<div class="sec-head"><h2>Kuttikkanam tourist places <em>near ELYS</em></h2><p class="lead">Distances are approximate, by road from Kuttikkanam.</p></div>
<div class="places">
{''.join(place_card(n, d, t) for n, d, t in PLACES)}
</div>
</div></section>

<section class="sec" id="how-to-reach"><div class="wrap">
<div class="sec-head"><h2>How to reach <em>Kuttikkanam</em></h2><p class="lead">Approximate distances and drive times. Hill roads are slower after dark and in heavy rain.</p></div>
<div class="route">
<div><h3>From Kottayam</h3><b>About 75 km</b><p>Around 2 to 2½ hours on the Kottayam–Kumily road (NH 183) via Ponkunnam and Mundakayam. Kottayam is the nearest major railway station, and KSRTC buses to Kumily stop at Kuttikkanam.</p></div>
<div><h3>From Kochi</h3><b>About 140–150 km</b><p>Around 4 to 4½ hours from Cochin International Airport or Ernakulam, usually via Kottayam and then the Kottayam–Kumily road. Pre-booked taxis are the easiest option.</p></div>
<div><h3>From Thekkady or Vagamon</h3><b>25–35 km</b><p>About an hour from Thekkady (Kumily) along NH 183, and about an hour from Vagamon by the hill road.</p></div>
</div>
<p style="margin-top:28px">Need directions or a taxi contact? <a href="{WA_MAIN}">WhatsApp us</a> and we'll help you plan the drive. Our address and map are on the <a href="contact.html">contact page</a>.</p>
</div></section>

{cta('Make ELYS <em>your base</em>', 'Explore by day, come back to a quiet villa and a bonfire.', 'a stay at ELYS')}
''' + FOOT

# ---------------- Contact ----------------
MAP_Q = f'{LAT},{LNG}'
PAGES['contact.html'] = head('contact.html',
    'Book a Villa in Kuttikkanam | Contact ELYS',
    'Book ELYS directly by WhatsApp or phone: +91 98507 52365 or +91 90378 80144. Address, map and WhatsApp enquiry for our villas in Kuttikkanam.',
    ld(BUSINESS), crumb='Contact') + f'''
<section class="sec"><div class="wrap">
<p class="crumb"><a href="index.html">Home</a> / Contact</p>
<h1>Book your villa in Kuttikkanam</h1>
<p class="lead">We take bookings by WhatsApp and phone. Send your dates, number of guests and which villa you'd like.</p>
<div class="contact-grid" style="margin-top:32px">
<div>
<ul class="clist">
<li><span>Phone and WhatsApp (main)</span><a href="tel:{PHONE1_TEL}">{PHONE1}</a> · <a href="{WA1}">WhatsApp</a></li>
<li><span>Phone</span><a href="tel:{PHONE2_TEL}">{PHONE2}</a> · <a href="{WA2}">WhatsApp</a></li>
<li><span>Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><span>Address</span>ELYS, {STREET},<br>{LOCALITY}, {DISTRICT}, {REGION} {PIN}</li>
<li><span>Follow us</span><a href="{IG}" rel="noopener" target="_blank">Instagram</a> · <a href="{FB}" rel="noopener" target="_blank">Facebook</a></li>
</ul>
<iframe class="map" title="Map showing ELYS in Kuttikkanam" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={MAP_Q}&amp;z=15&amp;output=embed"></iframe>
<p class="form-note"><a href="{MAP_LINK}" rel="noopener" target="_blank">Open in Google Maps for directions</a></p>
</div>
<div class="enq enq-desk" id="enquiry-desk">
<h2 style="font-size:34px">Send an <em>enquiry</em></h2>
<p>Message us on WhatsApp with your dates, number of guests and which villa you'd like, or give us a call. Contact us directly for the best rates.</p>
<div class="btns"><a class="btn btn-wa" href="{wa()}">{WA_SVG}WhatsApp {PHONE1}</a><a class="btn btn-line" href="tel:{PHONE1_TEL}"><span>Call {PHONE1}</span></a></div>
<p class="form-note">On your phone, this page shows a quick enquiry form that opens WhatsApp with your details filled in.</p>
</div>
<form class="enq" id="enquiry" novalidate hidden>
<h2 style="font-size:34px">Send an <em>enquiry</em></h2>
<div class="fgrid">
<div><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required></div>
<div><label for="phone">Phone (optional)</label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
<div class="full"><label for="stay">Which stay?</label><select id="stay" name="stay">
<option>Zephyr Pool Villa</option><option>Elys Luxury Villa</option><option>Full estate (both villas)</option><option>Not sure yet</option></select></div>
<div><label for="checkin">Check-in</label><input id="checkin" name="checkin" type="date"></div>
<div><label for="checkout">Check-out</label><input id="checkout" name="checkout" type="date"></div>
<div class="full"><label for="guests">Number of guests</label><input id="guests" name="guests" type="number" min="1" max="14" inputmode="numeric"></div>
<div class="full"><label for="message">Message (optional)</label><textarea id="message" name="message"></textarea></div>
</div>
<div class="btns"><button class="btn btn-wa" type="submit">{WA_SVG}Send on WhatsApp</button></div>
<p class="form-note">Your message opens in WhatsApp, ready to send. Nothing is stored on this website.</p>
</form>
</div>
</div></section>
''' + FOOT

# ---------------- Policies (text carried over from the previous site) ----------------
def policy(file, title, meta_title, desc, items):
    return head(file, meta_title, desc) + f'''
<section class="sec"><div class="wrap prose">
<p class="crumb"><a href="index.html">Home</a> / {title}</p>
<h1>{title}</h1>
<ul>{''.join(f'<li>{i}</li>' for i in items)}</ul>
<p>Questions? Call or WhatsApp <a href="tel:{PHONE1_TEL}">{PHONE1}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section>
''' + FOOT

PAGES['privacy-policy.html'] = policy('privacy-policy.html', 'Privacy Policy', 'Privacy Policy | ELYS Villas, Kuttikkanam',
    'How ELYS, Kuttikkanam handles your personal details for bookings and check-in.', [
    'We respect your privacy and will keep your personal details safe.',
    'We collect your name, contact info, and ID proof only for booking and check-in purposes.',
    'Your information is not shared with anyone, unless it’s needed by law or for services like payment.',
    'We may sometimes send you offers or updates, but you can choose to opt out anytime.',
    'All payments are made through secure, encrypted systems.'])
PAGES['terms-and-conditions.html'] = policy('terms-and-conditions.html', 'Terms &amp; Conditions', 'Terms and Conditions | ELYS Villas, Kuttikkanam',
    'Booking terms for stays at ELYS: Elys Luxury Villa and Zephyr Pool Villa, Kuttikkanam.', [
    'Your booking is confirmed only after we receive the advance payment.',
    'Guests must follow the rules of the property, shared at check-in.',
    'Any damages caused to the property will be charged to the guest.',
    'We reserve the right to cancel or refuse service if guests break rules or behave badly.',
    'Early check-in or late check-out depends on availability and may cost extra.',
    'If we have to cancel your booking for any reason, we will give you a full refund.',
    'Each booking includes the facilities of the booked villa only. The private pool is for Zephyr Pool Villa and full-estate guests.'])
PAGES['refund-cancellation-policy.html'] = policy('refund-cancellation-policy.html', 'Refund &amp; Cancellation Policy', 'Refund and Cancellation Policy | ELYS Kuttikkanam',
    'Cancellation and refund rules for stays at ELYS villas in Kuttikkanam.', [
    'If you cancel more than 10 days before your check-in date, you will get a full refund.',
    'If you cancel 3 to 10 days before check-in, you will get a credit voucher for the advance paid, which can be used for a stay within one year.',
    'If you cancel less than 3 days before check-in or don’t show up, no refund will be given.',
    'Refunds (if applicable) will be sent back to your original payment method within 7 working days.',
    'In case of emergencies like natural disasters, we may offer to reschedule your stay, based on availability.'])

# ---------------- 404 ----------------
PAGES['404.html'] = head('404.html', 'Page not found | ELYS Kuttikkanam', 'This page could not be found.',
    '<meta name="robots" content="noindex">').replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/') + f'''
<section class="sec"><div class="wrap prose">
<h1>This page has drifted off in the mist</h1>
<p class="lead">The page you were looking for isn't here. Try one of these instead.</p>
<div class="btns"><a class="btn btn-dark" href="/">Home</a><a class="btn btn-line" href="/zephyr-pool-villa-kuttikkanam.html">Zephyr Pool Villa</a><a class="btn btn-line" href="/contact.html">Contact</a></div>
</div></section>
''' + FOOT.replace('src="assets/', 'src="/assets/')

# ---------------- Write ----------------
def hero_card(page):
    # put the hero text on a translucent panel so it reads over any photo
    page = re.sub(r'(<section class="hero short">\n.*?\n<div class="wrap">)(.*?)(</div>\n</section>)', r'\1<div class="hero-card">\2</div>\3', page, count=1, flags=re.S)
    page = re.sub(r'(<div class="wrap hero-in">)(.*?)(</div>\n</section>)', r'\1<div class="hero-card">\2</div>\3', page, count=1, flags=re.S)
    return page
def btns_out(page):
    # keep the buttons outside the tinted panel
    return re.sub(r'(<div class="btns">(?:(?!</div>).)*</div>\n?)</div>(</div>\n</section>)', r'</div>\1\2', page, count=1, flags=re.S)
PAGES = {f: btns_out(hero_card(c)) if 'hero-card' in hero_card(c) else c for f, c in PAGES.items()}
for f, s in PAGES.items():
    if f == '404.html':
        s = re.sub(r'href="(?!https?:|tel:|mailto:|#|/)([^"]+)"', r'href="/\1"', s)
    assert s.count('<h1') == 1, f
    with open(os.path.join(OUT, f), 'w') as fh:
        fh.write(s)

INDEXABLE = [f for f in PAGES if f != '404.html']
with open(os.path.join(OUT, 'sitemap.xml'), 'w') as fh:
    fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for f in INDEXABLE:
        fh.write(f'  <url><loc>{SITE}{"" if f == "index.html" else f}</loc><lastmod>2026-12-22</lastmod></url>\n')
    fh.write('</urlset>\n')
with open(os.path.join(OUT, 'robots.txt'), 'w') as fh:
    fh.write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
print('Built', len(PAGES), 'pages')
