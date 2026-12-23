"""Build the live Trading Cards site from the editable source.
usage (from the repo root):  python3 tools/build.py
Reads source/index.html and source/data/, writes the live index.html, data/, sets/, brands/, og/,
trading-cards/, kolex/, search/, games/, 404.html, sitemap.xml and robots.txt.
Pictures live in img/ only (one copy, used by the preview and the live site).
It never touches the other sections (peripherals/, jerseys/, coins/): those belong to their own chats."""
import hashlib, os, re, shutil, sys
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
src, dst = os.path.join(ROOT, 'source'), ROOT
SECTIONS = ('peripherals', 'jerseys', 'coins')   # owned by other chats: read-only here
def snapshot():
    out = {}
    for s in SECTIONS:
        for d, _, fs in os.walk(os.path.join(dst, s)):
            for f in fs:
                q = os.path.join(d, f); out[q] = hashlib.sha1(open(q, 'rb').read()).hexdigest()
    return out
before = snapshot()
if os.path.isdir(os.path.join(dst, 'data')): shutil.rmtree(os.path.join(dst, 'data'))
shutil.copytree(os.path.join(src, 'data'), os.path.join(dst, 'data'))
h = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
h = re.sub(r'/?_blob/6fd51b3077f999e265ee19b2540e2e21', 'img/logo.png', h)
h, n = re.subn(r"\s*if\(h==='export'\)\{show\('vExport'\);[^\n]*?return\}", '', h); assert n == 1, 'export route'
h, n = re.subn(r'<section id="vExport" hidden>.*?</section>\n?', '', h, flags=re.S); assert n == 1, 'export section'
h = h.replace("'vList','vExport','heroBand'", "'vList','heroBand'")
h = re.sub(r"\$\('vExport'\)\.addEventListener\('click'.*?\n(?=\S)", '', h, flags=re.S)
h = re.sub(r'<!--preview-only-->.*?<!--/preview-only-->\n?', '', h, flags=re.S)
assert '_blob/' not in h and 'vExport' not in h and 'pvBtn' not in h, 'preview-only parts left'
# ---- clean addresses: one small page per set and brand, each with its own title and preview ----
import json, html as H
SITE = 'https://collectesports.com'
h = h.replace('<head>\n', '<head>\n<base href="/">\n<script>window.CE_CLEAN=1</script>\n', 1)
sets = json.load(open(os.path.join(src, 'data', 'sets.json'), encoding='utf-8'))
cards = json.load(open(os.path.join(src, 'data', 'cards.json'), encoding='utf-8'))
brands = {m.group(1): re.search(r"name:'([^']+)'", m.group(0)).group(1) for m in re.finditer(r"\{id:'([^']+)',g:'[po]'[^}]*\}", h)}
count = {}
for r in cards:
    for s in [r[1]] + ((r[11] if len(r) > 11 else None) or []):
        count[s] = count.get(s, 0) + 1
        par = sets.get(s, {}).get('parent')
        if par: count[par] = count.get(par, 0) + 1
import sys; sys.path.insert(0, os.path.dirname(__file__)); import og
if os.path.isdir(os.path.join(dst, 'og')): shutil.rmtree(os.path.join(dst, 'og'))
def share(key, title, sub, art=None, plate=None):
    rel = f'og/{key}.jpg'
    og.make(os.path.join(dst, rel), title, sub, os.path.join(dst, 'img', 'logo.png'), art, plate)
    return rel
def page(path, title, desc, image=None):
    t, d = H.escape(title), H.escape(desc)
    img = SITE + '/' + (image or 'img/logo.png')
    url = SITE + path
    meta = (f'<title>{t}</title>\n<meta name="description" content="{d}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="Collect Esports">\n'
            f'<meta property="og:title" content="{t}">\n<meta property="og:description" content="{d}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{H.escape(img)}">\n'
            f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{t}">\n'
            f'<meta name="twitter:description" content="{d}">\n<meta name="twitter:image" content="{H.escape(img)}">\n')
    out = re.sub(r'<title>.*?</title>\n', lambda m: meta, h, count=1)
    folder = os.path.join(dst, path.strip('/'))
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, 'index.html'), 'w', encoding='utf-8').write(out)
    return out
for d in ('sets', 'brands', 'trading-cards', 'kolex', 'search', 'games'):
    assert d not in SECTIONS
    if os.path.isdir(os.path.join(dst, d)): shutil.rmtree(os.path.join(dst, d))
urls = ['/', '/trading-cards/', '/kolex/']
P = lambda r: os.path.join(dst, r)
mix = [P(sets[k]['box']) for k in ('owl-2020-series-2', 'kc-blue-rising', 'cs-2025-undisputed') if k in sets and sets[k].get('box')]
kmix = [P(s['box']) for k, s in sets.items() if (s.get('brand') or 'kolex') == 'kolex' and s.get('box') and not s.get('parent')][:3]
nsets = sum(1 for s in sets.values() if not s.get('parent'))
home = page('/', 'Collect Esports | Esports trading card checklists',
            'Checklists for esports trading cards from Kolex, Upper Deck Esports, Riot Games, Glorious Soul, Gentle M8s, Karmine Corp and more, with card pictures, rarities and circulation.',
            share('home', 'Esports trading card checklists', f'{len(cards):,} cards  ·  {nsets} sets', mix))
open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(home)
open(os.path.join(dst, '404.html'), 'w', encoding='utf-8').write(home)
page('/trading-cards/', 'Trading cards | Collect Esports', 'Every esports trading card brand and set on Collect Esports, from card publishers to esports organisations.', share('trading-cards', 'Trading cards', 'Every esports card brand and set, with full checklists', mix))
page('/kolex/', 'Kolex set lists | Collect Esports', 'Every Kolex esports trading card set, with full checklists, card pictures, rarities and circulation.', share('kolex', 'Kolex set lists', 'Full checklists with pictures, rarities and circulation', kmix))
page('/search/', 'Search all cards | Collect Esports', 'Search every esports trading card by player, team, card category or rarity.', share('search', 'Search every card', 'By player, team, card category or rarity', mix))
for bid, name in brands.items():
    if bid == 'kolex': continue
    bm = re.search(r"\{id:'" + re.escape(bid) + r"'[^}]*\}", h).group(0)
    lg = re.search(r"logo:'([^']+)'", bm); bgc = re.search(r"bg:'([^']+)'", bm)
    nb = sum(1 for s in sets.values() if s.get('brand') == bid and not s.get('parent'))
    kind = 'Card publisher' if "g:'p'" in bm else 'Esports organisation'
    page(f'/brands/{bid}/', f'{name} trading cards | Collect Esports', f'{name} esports trading card sets and products, with checklists and card pictures.',
         share('brand-' + bid, name, f'{kind}  ·  {nb} set' + ('' if nb == 1 else 's'), None, (P(lg.group(1)), bgc.group(1) if bgc else '#111') if lg else None))
    urls.append(f'/brands/{bid}/')
# ---- games: read from the GAMES list in source/index.html, same rules as the page (cats + sets - not) ----
block = re.search(r'const GAMES=\[(.*?)\];', h, re.S).group(1)
games = []
for m in re.finditer(r"\{id:'([^']+)',name:'([^']+)',c:'([^']+)'([^}]*)\}", block):
    lst = lambda k: re.findall(r"'([^']+)'", (re.search(r'\b' + k + r':\[([^\]]*)\]', m.group(4)) or [''])[0])
    games.append((m.group(1), m.group(2), lst('cats'), lst('sets'), lst('not')))
assert games and len(games) == block.count('{id:'), 'games list not read in full'
# signature sets count as part of their main set, as groupSets() does on the page
_ids = {(s.get('category'), s['name'].lower()): k for k, s in sets.items()}
def is_sub(sid):
    s = sets[sid]; m = re.match(r'^(.*?)\s+-\s+(?:promo\s+)?signatures?(?:\s+series)?$', s['name'], re.I)
    if s.get('parent') or (m and _ids.get((s.get('category'), m.group(1).lower()), sid) != sid): return True
    if not re.match(r'^signatures?( series)?$', s.get('setName') or '', re.I): return False
    ts = {r[5] for r in cards if r[1] == sid}
    pre = {re.sub(r'\s*signatures?$', '', t, flags=re.I).strip().lower() for t in ts}
    return len(pre) == 1 and all(re.search(r'signatures?$', t, re.I) for t in ts) and any(
        k != sid and y.get('category') == s.get('category') and y.get('year') == s.get('year') and (y.get('setName') or '').lower() in pre for k, y in sets.items())
def in_game(g, sid): return sid in sets and sid not in g[4] and (sets[sid].get('category') in g[2] or sid in g[3])
page('/games/', 'Trading cards by game | Collect Esports', 'Esports trading card sets sorted by game: ' + ', '.join(g[1] for g in games if g[0] != 'multi-game') + ' and more.',
     share('games', 'Trading cards by game', f'{len(games)} games and categories, every brand', mix))
urls.append('/games/')
for g in games:
    gs = [k for k, s in sets.items() if in_game(g, k) and not is_sub(k)]
    if not gs: continue
    nc = sum(1 for r in cards if r[1] not in g[4] and in_game(g, r[10] if r[10] in sets else r[1]))
    ns = f'{len(gs)} set' + ('' if len(gs) == 1 else 's')
    boxes = [P(sets[k]['box']) for k in sorted(gs, key=lambda k: -(sets[k].get('year') or 0)) if sets[k].get('box')][:3]
    names = list(dict.fromkeys(brands.get(sets[k].get('brand') or 'kolex', 'Kolex') for k in gs))
    page(f'/games/{g[0]}/', f'{g[1]} trading cards | Collect Esports',
         f'{g[1]} esports trading cards: {ns} from {", ".join(names)}' + (f', {nc:,} cards with checklists.' if nc else '. Checklists coming soon.'),
         share('game-' + g[0], g[1] + ' cards', f'{ns}  ·  ' + (f'{nc:,} cards' if nc else 'Checklists coming soon'), boxes or None))
    urls.append(f'/games/{g[0]}/')
for sid, s in sets.items():
    bn = brands.get(s.get('brand') or 'kolex', 'Kolex')
    n = count.get(sid, 0)
    desc = (f'Full {bn} {s["name"]} checklist: {n:,} cards with pictures, rarities' + (' and circulation.' if bn == 'Kolex' else ' and teams.')) if n else f'{bn} {s["name"]}: checklist coming soon.'
    sub = '  ·  '.join(x for x in (bn, str(s['year']) if s.get('year') else '', f'{n:,} cards' if n else 'Checklist coming soon') if x)
    page(f'/sets/{sid}/', f'{s["name"]} checklist | {bn} | Collect Esports', desc, share('set-' + sid, s['name'], sub, P(s['box']) if s.get('box') else None))
    if not s.get('parent'): urls.append(f'/sets/{sid}/')
urls += [f'/{s}/' for s in SECTIONS if os.path.exists(os.path.join(dst, s, 'index.html'))]
open(os.path.join(dst, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(dst, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /source/\nDisallow: /tools/\nSitemap: {SITE}/sitemap.xml\n')
print('pages', len(urls), 'in sitemap')
open(os.path.join(dst, '.nojekyll'), 'w').close()
assert snapshot() == before, 'the build changed another section; it must not'
print('built', len(h), 'bytes')
