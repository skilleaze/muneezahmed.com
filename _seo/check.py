#!/usr/bin/env python3
"""Pre-publish checks (Autopilot section 9). Exit code 1 on any error.
Usage: python3 _seo/check.py [--live]   (--live also fetches key URLs from the live site)
Checks every indexable page: one title, one H1, description, canonical, valid JSON-LD,
no {city}/undefined, unique titles and descriptions, internal links that resolve,
sitemap URLs that exist, robots.txt sitemaps that exist.
"""
import os, re, sys, json, glob, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.muneezahmed.com"
SKIP = ("admin/", "_seo/", "seo/", "node_modules/", "proposal/", "404.html")
errors, warns = [], []
KNOWN = [l.strip() for l in open(os.path.join(ROOT, "_seo", "known-broken.txt")) if l.strip() and not l.startswith("#")] if os.path.isfile(os.path.join(ROOT, "_seo", "known-broken.txt")) else []
redirects = set()
try:
    v = json.load(open(os.path.join(ROOT, "vercel.json")))
    redirects = {r["source"] for r in v.get("redirects", []) if ":" not in r["source"]}
except Exception as e:
    errors.append(f"vercel.json: {e}")

def exists(path):
    path = path.split("#")[0].split("?")[0].rstrip("/") or "/"
    if path == "/": return True
    if path in redirects: return True
    p = os.path.join(ROOT, path.lstrip("/"))
    return os.path.isfile(p + ".html") or os.path.isfile(p) or os.path.isfile(os.path.join(p, "index.html"))

files = [f for f in glob.glob(os.path.join(ROOT, "**/*.html"), recursive=True) if not os.path.relpath(f, ROOT).startswith(SKIP)]
titles, descs = {}, {}
for f in files:
    rel = os.path.relpath(f, ROOT); t = open(f, encoding="utf-8", errors="replace").read()
    if re.search(r'name="robots" content="[^"]*noindex', t): continue
    tt = re.findall(r"<title>(.*?)</title>", t, re.S)
    if len(tt) != 1: errors.append(f"{rel}: {len(tt)} titles")
    else: titles.setdefault(tt[0].strip(), []).append(rel)
    if rel != "index.html" and len(re.findall(r"<h1[\s>]", t)) != 1: errors.append(f"{rel}: {len(re.findall(r'<h1[\\s>]', t))} H1")
    d = re.findall(r'<meta name="description" content="([^"]*)"', t)
    if len(d) != 1 or not d[0].strip(): errors.append(f"{rel}: description missing")
    else: descs.setdefault(d[0], []).append(rel)
    if len(re.findall(r'<link rel="canonical"', t)) != 1: errors.append(f"{rel}: canonical count")
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    if re.search(r"\{city\}|\{kw\}|>\s*undefined\s*<|\bNaN\b", body): errors.append(f"{rel}: placeholder text")
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: json.loads(m.group(1))
        except Exception as e: errors.append(f"{rel}: bad JSON-LD {e}")
    for h in set(re.findall(r'href="(/[^"]*)"', t)):
        if h.startswith(("//", "/#")) or h.endswith((".css", ".js", ".png", ".svg", ".xml", ".txt", ".webmanifest", ".ico")): continue
        if not exists(h):
            (warns if any(h.startswith(k) for k in KNOWN) else errors).append(f"{rel}: broken link {h}")
for k, v in titles.items():
    if len(v) > 1: errors.append(f"duplicate title '{k}': {v[:3]}")
for k, v in descs.items():
    if len(v) > 1: warns.append(f"duplicate description on {len(v)} pages: {v[:2]}")
robots = open(os.path.join(ROOT, "robots.txt")).read()
for sm in re.findall(r"Sitemap: (\S+)", robots):
    if not os.path.isfile(os.path.join(ROOT, sm.replace(SITE + "/", ""))): errors.append(f"robots sitemap missing: {sm}")
for agent in ["Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "Claude-SearchBot", "Claude-User", "ClaudeBot", "PerplexityBot"]:
    if f"User-agent: {agent}" not in robots: warns.append(f"robots.txt has no explicit group for {agent} (covered by *)")
n = 0
for sm in glob.glob(os.path.join(ROOT, "sitemap*.xml")):
    for loc in re.findall(r"<loc>(.*?)</loc>", open(sm).read()):
        if loc.endswith(".xml"): continue
        n += 1
        if not exists(loc.replace(SITE, "") or "/"): errors.append(f"{os.path.basename(sm)}: no page for {loc}")
if "--live" in sys.argv:
    for u in ["/", "/about", "/guides", "/robots.txt", "/sitemap-index.xml", "/llms.txt"]:
        try:
            r = urllib.request.urlopen(urllib.request.Request(SITE + u, headers={"User-Agent": "Mozilla/5.0 autopilot-check"}), timeout=20)
            if r.status != 200: errors.append(f"live {u}: {r.status}")
        except Exception as e: errors.append(f"live {u}: {e}")
print(f"{len(files)} html files, {len(titles)} indexable titles, {n} sitemap URLs, {len(errors)} errors, {len(warns)} warnings")
for e in errors[:60]: print("ERROR", e)
for w in warns[:15]: print("WARN ", w)
sys.exit(1 if errors else 0)
