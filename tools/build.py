"""Build the live website from the working copy of the Collect Esports set lists.
usage: python3 tools/build.py <source folder> <repo folder>
Copies index.html, data/ and img/, swaps preview-only parts for their live versions."""
import os, re, shutil, sys
src, dst = sys.argv[1], sys.argv[2]
for d in ('data', 'img'):
    if os.path.isdir(os.path.join(dst, d)): shutil.rmtree(os.path.join(dst, d))
    shutil.copytree(os.path.join(src, d), os.path.join(dst, d))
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
def page(path, title, desc, image=None):
    t, d = H.escape(title), H.escape(desc)
    img = SITE + '/' + (image or 'img/logo.png')
    url = SITE + path
    meta = (f'<title>{t}</title>\n<meta name="description" content="{d}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="Collect Esports">\n'
            f'<meta property="og:title" content="{t}">\n<meta property="og:description" content="{d}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{H.escape(img)}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n')
    out = re.sub(r'<title>.*?</title>\n', lambda m: meta, h, count=1)
    folder = os.path.join(dst, path.strip('/'))
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, 'index.html'), 'w', encoding='utf-8').write(out)
    return out
for d in ('sets', 'brands', 'trading-cards', 'kolex', 'search'):
    if os.path.isdir(os.path.join(dst, d)): shutil.rmtree(os.path.join(dst, d))
urls = ['/', '/trading-cards/', '/kolex/']
home = page('/', 'Collect Esports | Esports trading card checklists',
            'Checklists for esports trading cards from Kolex, Upper Deck Esports, Riot Games, Glorious Soul, Gentle M8s, Karmine Corp and more, with card pictures, rarities and circulation.')
open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(home)
open(os.path.join(dst, '404.html'), 'w', encoding='utf-8').write(home)
page('/trading-cards/', 'Trading cards | Collect Esports', 'Every esports trading card brand and set on Collect Esports, from card publishers to esports organisations.')
page('/kolex/', 'Kolex set lists | Collect Esports', 'Every Kolex esports trading card set, with full checklists, card pictures, rarities and circulation.')
page('/search/', 'Search all cards | Collect Esports', 'Search every esports trading card by player, team, card category or rarity.')
for bid, name in brands.items():
    if bid == 'kolex': continue
    page(f'/brands/{bid}/', f'{name} trading cards | Collect Esports', f'{name} esports trading card sets and products, with checklists and card pictures.')
    urls.append(f'/brands/{bid}/')
for sid, s in sets.items():
    bn = brands.get(s.get('brand') or 'kolex', 'Kolex')
    n = count.get(sid, 0)
    desc = (f'Full {bn} {s["name"]} checklist: {n:,} cards with pictures, rarities' + (' and circulation.' if bn == 'Kolex' else ' and teams.')) if n else f'{bn} {s["name"]}: checklist coming soon.'
    page(f'/sets/{sid}/', f'{s["name"]} checklist | {bn} | Collect Esports', desc, s.get('box'))
    if not s.get('parent'): urls.append(f'/sets/{sid}/')
open(os.path.join(dst, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(dst, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('pages', len(urls), 'in sitemap')
open(os.path.join(dst, '.nojekyll'), 'w').close()
print('built', len(h), 'bytes')
