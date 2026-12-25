#!/usr/bin/env python3
"""Builds /city/keyword pages and /city hubs for the open home cities.

Usage:  python3 _seo/city_keyword.py            (rebuild all open cities)
        python3 _seo/city_keyword.py --open udupi  (mark a city open, then rebuild)

Facts come only from _seo/home-cities.json (each city has a source) and the
live site. Title: "Keyword in City | Muneez Ahmed". H1: "Keyword in City".
"""
import json, os, re, sys, html, datetime
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.muneezahmed.com"
DATA = os.path.join(ROOT, "_seo", "home-cities.json")
TODAY = datetime.date.today().isoformat()
E = html.escape

KEYWORDS = {
  "digital-marketing-consultant": {
    "name": "Digital Marketing Consultant",
    "dubai": "/dubai/digital-marketing-consultant",
    "guide": ("/guides/best-digital-marketing-agency-in-mangalore", "How to choose a digital marketing agency in Mangalore"),
    "answer": "Muneez Ahmed is a digital marketing consultant who works with {city} businesses online from Dubai. He audits what you spend today, writes a 90-day plan for Google, Meta and WhatsApp, and runs or oversees the campaigns. Across 50+ client businesses his campaigns average a 6.2x return on ad spend.",
    "does": [("Audit", "A clear look at your ads, website, Google profile and tracking, with what to stop, fix and keep."),
             ("90-day plan", "Which channels, which offers, what budget and what a good result looks like each month."),
             ("Campaigns", "Google Search and Maps, Instagram and Facebook, and YouTube, set up to bring calls, visits and WhatsApp chats."),
             ("Agency oversight", "If you already pay an agency, a second pair of eyes on their reports and spend.")],
    "local": "For {city}, the plan usually starts with {first}",
    "faqs": [("Do you need to be in {city} to run my marketing?", "No. The work is done online with video calls, shared dashboards and WhatsApp. India is 1.5 hours ahead of Dubai, so working hours overlap almost fully."),
             ("Can you target customers in the Gulf as well as in {city}?", "Yes. Campaigns can run in India and the GCC at the same time, with separate budgets, languages and offers for each."),
             ("What do I need to start?", "Access to your ad accounts if you have them, your Google Business Profile, and one person who knows your prices and stock.")],
  },
  "seo-consultant": {
    "name": "SEO Consultant",
    "dubai": "/dubai/seo",
    "guide": ("/guides/best-ai-social-media-manager", "Questions to ask an AI social media manager"),
    "answer": "Muneez Ahmed is an SEO consultant who helps {city} businesses get found on Google and in AI answers. He fixes the technical basics, builds pages for what local customers really search, sets up the Google Business Profile and tracks calls and enquiries. He works online from Dubai.",
    "does": [("Technical fixes", "Speed on phones, titles, page data, broken links and indexing, fixed in the order that matters most."),
             ("Local SEO", "Google Business Profile, Maps ranking, reviews from real customers and consistent business details."),
             ("Content that answers", "Pages and short guides for the questions people in {city} ask, in the right language."),
             ("AI search", "Clear facts and direct answers so ChatGPT, Gemini and Perplexity can name you correctly.")],
    "local": "In {city}, SEO usually starts with {first}",
    "faqs": [("How long does SEO take in {city}?", "Local Maps results can move within weeks once the profile and website are fixed. Wider rankings usually take three to six months. Nobody can promise first place."),
             ("Should my website be in English or a local language?", "Usually English plus the language your customers search in. We check real search terms before writing anything."),
             ("Do you build backlinks?", "Only honest ones: listings, partners, suppliers, local news and useful content. Never bought links.")],
  },
  "ai-consultant": {
    "name": "AI Consultant",
    "dubai": "/dubai/ai-consultant",
    "guide": ("/guides/best-ai-consultancy-in-dubai", "Questions to ask an AI consultancy"),
    "answer": "Muneez Ahmed is an AI consultant who helps {city} business owners use AI where it saves real time: answering customer messages, preparing quotes and documents, and spotting problems in sales data. He starts with one process, measures it, and only then expands. He works online from Dubai.",
    "does": [("Find the right job for AI", "One task that repeats every day, follows clear rules and can be measured."),
             ("AI assistants", "Replies on WhatsApp, Instagram and your website in your own tone, with a person approving anything risky."),
             ("Documents and data", "Quotes, invoices, reports and summaries prepared from the data you already have."),
             ("Training", "Short, practical sessions so your team uses the tools safely and actually keeps using them.")],
    "local": "For a {city} business, the first AI project is often {first}",
    "faqs": [("Is AI worth it for a small business in {city}?", "Only where it removes real work. If a task takes a few minutes a day, a simple template may be enough. We check that first."),
             ("Will AI replace my staff?", "No. The aim is to take the repetitive part off their desk so they can spend time with customers."),
             ("Is my customer data safe?", "Data stays in tools you control, and access is limited to what each task needs.")],
  },
  "automation-consultant": {
    "name": "Automation Consultant",
    "dubai": "/dubai/ai-automation",
    "guide": ("/guides/best-whatsapp-chatbot-for-business", "What matters in a WhatsApp chatbot"),
    "answer": "Muneez Ahmed is an automation consultant who connects the tools {city} businesses already use: WhatsApp, spreadsheets, CRM, ads and accounting. Leads are saved automatically, follow-ups go out on time and owners see the numbers in one dashboard. Where needed he builds a custom CRM or ERP. He works online from Dubai.",
    "does": [("Lead capture", "Every enquiry from ads, website, Instagram and WhatsApp saved in one place with its source."),
             ("Follow-ups", "Reminders and messages that go out on time, so no lead waits until tomorrow."),
             ("Custom CRM and ERP", "When off-the-shelf tools do not fit, a system built around how your business really works."),
             ("Dashboards", "Sales, stock and marketing numbers in one view, updated without copying sheets.")],
    "local": "In {city}, automation usually starts with {first}",
    "faqs": [("What is the first thing worth automating?", "Usually lead capture and follow-up, because lost enquiries are lost money and the result is easy to measure."),
             ("Do I need new software?", "Often not. Many businesses already have what they need and only have to connect it."),
             ("Can my team in the Gulf and in {city} use the same system?", "Yes. Everything runs online, so family members or managers abroad can see the same dashboard.")],
  },
}

FIRST = {
  "digital-marketing-consultant": ["a Google Business Profile and Maps ads that bring walk-in customers.", "separate campaigns for local buyers and for families in the Gulf.", "Instagram content that shows the product clearly, then ads that send people to WhatsApp."],
  "seo-consultant": ["the Google Business Profile, because most local searches end on Maps.", "a few strong pages in English and the local language rather than many thin ones.", "fixing a slow mobile site, because most visitors arrive on a phone."],
  "ai-consultant": ["a WhatsApp assistant that answers common questions about prices, timings and stock.", "preparing quotes and invoices from a spreadsheet instead of typing them by hand.", "a weekly summary of sales and enquiries that the owner can read in two minutes."],
  "automation-consultant": ["saving every WhatsApp and ad enquiry into one sheet or CRM.", "automatic reminders for payments, appointments and follow-ups.", "a simple dashboard that a family member abroad can check."],
}

def load():
    return json.load(open(DATA))

def head(title, desc, url, schema):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0F0F0F">
<link rel="icon" href="/favicon.png" type="image/png" sizes="64x64">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Muneez Ahmed">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="/assets/guide.css">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-1FSNC44H0K"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-1FSNC44H0K');</script>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
<header class="cp-head"><div class="cp-w"><a class="cp-logo" href="/" aria-label="Muneez Ahmed home"><img src="/images/muneez-ahmed-96.png" alt="" width="30" height="30" style="border-radius:50%">Muneez Ahmed</a><nav aria-label="Main"><a href="/">Home</a><a href="/services">Services</a><a href="/case-studies">Case studies</a><a href="/guides">Guides</a><a href="/about">About</a></nav><a class="cp-btn cp-small" href="/#contact">Book a strategy call</a></div></header>
<main>"""

FOOT = """</main>
<footer class="cp-foot"><div class="cp-w"><p>Muneez Ahmed. AI and growth consultant, Dubai. <a href="mailto:hello@muneezahmed.com">hello@muneezahmed.com</a></p><p><a href="/">Home</a> <a href="/about">About</a> <a href="/services">Services</a> <a href="/guides">Guides</a> <a href="/privacy-policy">Privacy</a></p></div></footer>
<script src="/ma-track.js" defer></script>
</body>
</html>
"""

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def page(slug, c, kw, k, cities, idx):
    city = c["name"]; url = f"{SITE}/{slug}/{kw}"
    title = f"{k['name']} in {city} | Muneez Ahmed"
    h1 = f"{k['name']} in {city}"
    answer = k["answer"].format(city=city)
    first = FIRST[kw][idx % 3]
    desc = f"{k['name']} in {city}: " + answer.split(". ", 1)[1].split(". ")[0] + "."
    if len(desc) > 158: desc = desc[:155].rsplit(" ", 1)[0] + "…"
    faqs = [(q.format(city=city), a.format(city=city)) for q, a in k["faqs"]]
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": h1, "serviceType": k["name"], "url": url, "description": answer,
         "provider": {"@type": "Person", "@id": SITE + "/#person", "name": "Muneez Ahmed", "url": SITE + "/"},
         "areaServed": {"@type": "City", "name": city, "containedInPlace": {"@type": "AdministrativeArea", "name": c["region"]}}},
        crumbs([("Home", "/"), (city, f"/{slug}"), (k["name"], f"/{slug}/{kw}")]),
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]}
    does = "".join(f'<div class="cp-card"><h3>{E(t)}</h3><p>{E(d.format(city=city))}</p></div>' for t, d in k["does"])
    needs = "".join(f"<li>{E(n)}</li>" for n in c["needs"])
    local = f"""<section class="cp-sec cp-alt"><div class="cp-w cp-two"><div><h2>What matters in {E(city)}</h2></div><div>
<p>{E(c['known'])}</p><p><strong>Languages:</strong> {E(c['languages'])}</p><p><strong>Typical clients:</strong> {E(c['business'])}</p>
<ul>{needs}</ul><p>{E(c['angle'])}</p><p>{E(k['local'].format(city=city, first=first))}</p><p>{E(c.get('kw',{}).get(kw,''))}</p>
<p class="cp-note">City facts: <a href="{c['source']}" rel="nofollow noopener">source</a>.</p></div></div></section>"""
    service = f"""<section class="cp-sec"><div class="cp-w"><h2>What I do as your {E(k['name'].lower())}</h2><div class="cp-cards">{does}</div></div></section>"""
    how = f"""<section class="cp-sec"><div class="cp-w cp-two"><div><h2>How it works from Dubai</h2></div><div>
<p>I am based in Dubai and work with {E(city)} businesses online. India is 1.5 hours ahead of Dubai, so our working days overlap almost completely. We start with a free strategy call, then I send a short written plan with what I would do first and what it should change.</p>
<p>You keep ownership of every account, page and piece of data. See the <a href="{k['dubai']}">{E(k['name'].lower())} service in Dubai</a> for the full method, or read the <a href="/case-studies">case studies</a>.</p></div></div></section>"""
    order = [service, local, how] if idx % 2 == 0 else [local, service, how]
    faq = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faqs)
    others = [f'<li><a href="/{slug}/{o}">{E(KEYWORDS[o]["name"])} in {E(city)}</a></li>' for o in KEYWORDS if o != kw]
    near = [f'<li><a href="/{s}/{kw}">{E(k["name"])} in {E(cities[s]["name"])}</a></li>' for s in cities if s != slug]
    body = f"""<section class="cp-hero"><div class="cp-w"><p class="cp-crumbs"><a href="/">Home</a> / <a href="/{slug}">{E(city)}</a> / {E(k['name'])}</p><p class="cp-eye">{E(c['region'])}</p><h1>{E(h1)}</h1><p class="cp-lead">{E(answer)}</p><div class="cp-acts"><a class="cp-btn" href="/#contact">Book a free strategy call</a><a class="cp-btn cp-ghost" href="/case-studies">See results</a></div></div></section>
{''.join(order)}
<section class="cp-sec cp-alt"><div class="cp-w cp-narrow"><h2>Questions from {E(city)} businesses</h2>{faq}</div></section>
<section class="cp-sec"><div class="cp-w"><h2>More in {E(city)}</h2><ul class="cp-links">{''.join(others)}</ul><h3>Nearby cities</h3><ul class="cp-links cp-cols">{''.join(near)}</ul><h3>Read next</h3><ul class="cp-links"><li><a href="{k['guide'][0]}">{E(k['guide'][1])}</a></li></ul></div></section>
<section class="cp-cta"><div class="cp-w"><h2>Talk about your {E(city)} business</h2><p>A free 30-minute call. You leave with a clear first step, whether or not we work together.</p><a class="cp-btn" href="/#contact">Book a strategy call</a></div></section>"""
    return head(title, desc, url, schema) + body + FOOT

def hub(slug, c, cities):
    city = c["name"]; url = f"{SITE}/{slug}"
    title = f"AI and Digital Marketing Consultant in {city} | Muneez Ahmed"
    desc = f"Muneez Ahmed helps {city} businesses with digital marketing, SEO, AI and automation, working online from Dubai."
    schema = {"@context": "https://schema.org", "@graph": [crumbs([("Home", "/"), (city, f"/{slug}")])]}
    cards = "".join(f'<div class="cp-card"><h3><a href="/{slug}/{kw}">{E(k["name"])} in {E(city)}</a></h3><p>{E(k["answer"].format(city=city).split(". ")[1])}.</p></div>' for kw, k in KEYWORDS.items())
    near = "".join(f'<li><a href="/{s}">{E(cities[s]["name"])}</a></li>' for s in cities if s != slug)
    body = f"""<section class="cp-hero"><div class="cp-w"><p class="cp-crumbs"><a href="/">Home</a> / {E(city)}</p><p class="cp-eye">{E(c['region'])}</p><h1>Growth consultant for {E(city)} businesses</h1><p class="cp-lead">Muneez Ahmed is an AI and growth consultant based in Dubai. He works online with {E(city)} businesses on digital marketing, SEO, AI and automation.</p></div></section>
<section class="cp-sec"><div class="cp-w"><h2>Services in {E(city)}</h2><div class="cp-cards">{cards}</div></div></section>
<section class="cp-sec cp-alt"><div class="cp-w cp-two"><div><h2>About {E(city)}</h2></div><div><p>{E(c['known'])}</p><p>{E(c['angle'])}</p><p class="cp-note">City facts: <a href="{c['source']}" rel="nofollow noopener">source</a>.</p></div></div></section>
<section class="cp-sec"><div class="cp-w"><h2>Nearby cities</h2><ul class="cp-links cp-cols">{near}</ul></div></section>"""
    return head(title, desc, url, schema) + body + FOOT


def link_block(cities):
    """Keeps a 'Home cities' block on /other-pages and /services, between markers."""
    import re as _re
    cards = "".join(f'<a class="card link-card" href="/{s}"><span>{E(c["name"])}</span><i data-lucide="arrow-up-right" style="width:16px;height:16px"></i></a>' for s, c in cities.items())
    svc = "".join(f'<a class="card link-card" href="/{s}/{kw}"><span>{E(k["name"])} in {E(c["name"])}</span><i data-lucide="arrow-up-right" style="width:16px;height:16px"></i></a>' for s, c in cities.items() for kw, k in KEYWORDS.items())
    block = f'<!--homecities:start--><section class="sec" style="padding:2rem 0"><div class="wrap"><h2 class="h3" style="font-size:1.4rem;margin-bottom:1rem">Home cities · South India</h2><div class="grid" style="--min:260px;gap:.75rem">{cards}{svc}</div></div></section><!--homecities:end-->'
    for f, anchor in (("other-pages.html", '<section class="sec" style="padding:2rem 0"><div class="wrap"><h2 class="h3" style="font-size:1.4rem;margin-bottom:1rem">Dubai · Marketing</h2>'),):
        fp = os.path.join(ROOT, f); t = open(fp).read()
        if "<!--homecities:start-->" in t:
            t = _re.sub(r"<!--homecities:start-->.*?<!--homecities:end-->", block, t, flags=_re.S)
        else:
            if anchor not in t: raise SystemExit("anchor missing in " + f)
            t = t.replace(anchor, block + anchor, 1)
        open(fp, "w").write(t)

def main():
    d = load()
    if "--open" in sys.argv:
        s = sys.argv[sys.argv.index("--open") + 1]
        d["cities"][s]["open"] = True; d["cities"][s]["opened"] = TODAY
        json.dump(d, open(DATA, "w"), indent=2, ensure_ascii=False)
    cities = {s: c for s, c in d["cities"].items() if c.get("open")}
    urls = []
    for idx, (slug, c) in enumerate(cities.items()):
        os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
        open(os.path.join(ROOT, slug + ".html"), "w").write(hub(slug, c, cities)); urls.append(f"/{slug}")
        for kw, k in KEYWORDS.items():
            open(os.path.join(ROOT, slug, kw + ".html"), "w").write(page(slug, c, kw, k, cities, idx)); urls.append(f"/{slug}/{kw}")
    link_block(cities)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        c = cities[u.split("/")[1]]
        sm += f"<url><loc>{SITE}{u}</loc><lastmod>{c.get('opened', TODAY)}</lastmod></url>\n"
    open(os.path.join(ROOT, "sitemap-home-cities.xml"), "w").write(sm + "</urlset>\n")
    # similarity check: same keyword across cities must stay under 70%
    def text(p): return re.sub(r"<[^>]+>", " ", open(os.path.join(ROOT, p.strip("/") + ".html")).read().split("<main>")[1])
    worst = 0
    for kw in KEYWORDS:
        ps = [text(f"{s}/{kw}") for s in cities]
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                worst = max(worst, SequenceMatcher(None, ps[i], ps[j]).ratio())
    print(f"{len(urls)} pages, worst same-keyword similarity {worst:.2f}")
    if worst > 0.70: sys.exit("Too similar: improve the city facts before publishing")

if __name__ == "__main__":
    main()
