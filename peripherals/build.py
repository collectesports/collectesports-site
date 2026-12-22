"""Builds the Peripherals section from peripherals/data/items.json. Run from the repo root:
    python3 peripherals/build.py                 live pages: peripherals/index.html and peripherals/<brand or player>/index.html
    python3 peripherals/build.py --preview DIR   one-page preview (index.html + img/) for the preview artifact
Edit data/items.json (content) or this file (layout), never the built pages.
Pictures go in peripherals/img/ and are named in "logo" (brands, people) or "img" (items), e.g. "img/razer.webp"."""
import html, json, os, re, shutil, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools')); import og
e = lambda s: html.escape(str(s), quote=True)
D = json.load(open(os.path.join(HERE, 'data/items.json'), encoding='utf-8'))
PREVIEW = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == '--preview' else None
SITE = 'https://collectesports.com'
INTRO = 'Esports mice, keyboards, headsets, controllers and mousepads made with teams, players and games. Pick a brand, team, player or league to see their releases.'
link = lambda k: ('#' + k if k else '#peripherals') if PREVIEW else '/peripherals/' + (k + '/' if k else '')
pic = lambda p: p if PREVIEW else '/peripherals/' + p
S = 'fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
ICON = {
 'Mouse': f'<rect x="20" y="8" width="24" height="46" rx="12" {S}/><path d="M32 8v16M20 26h24" {S}/>',
 'Keyboard': f'<rect x="5" y="18" width="54" height="28" rx="3" {S}/><path d="M13 27h2M22 27h2M31 27h2M40 27h2M49 27h2M13 37h2M22 37h20M49 37h2" {S}/>',
 'Headset': f'<path d="M12 38v-7a20 20 0 0 1 40 0v7M52 48c0 6-6 8-14 8" {S}/><rect x="8" y="34" width="10" height="16" rx="4" {S}/><rect x="46" y="34" width="10" height="16" rx="4" {S}/>',
 'Mousepad': f'<rect x="6" y="14" width="52" height="36" rx="4" {S}/><rect x="38" y="24" width="11" height="17" rx="5.5" {S}/><path d="M43.500 24v6" {S}/>',
 'Controller': f'<path d="M20 18h24c8 0 12 10 13 22 1 9-8 10-12 3l-3-5H22l-3 5c-4 7-13 6-12-3 1-12 5-22 13-22z" {S}/><path d="M22 24v8M18 28h8M42 26h1M46 30h1" {S}/>',
 'Bundle': f'<path d="M8 20l24-11 24 11v25L32 56 8 45zM8 20l24 11 24-11M32 31v25M20 14.500l24 11" {S}/>',
 'Earphones': f'<circle cx="18" cy="18" r="7" {S}/><circle cx="46" cy="18" r="7" {S}/><path d="M18 25v10c0 8 14 6 14 14v7M46 25v10c0 8-14 6-14 14" {S}/>',
 'Speaker tags': f'<circle cx="22" cy="32" r="15" {S}/><path d="M37 19a15 15 0 1 1 0 26" {S}/><circle cx="22" cy="32" r="5" {S}/>'}
BRAND = {b['id']: b['name'] for b in D['brands']}
plural = lambda n: f'{n} release' + ('' if n == 1 else 's')
# an item shows on its brand's page and on every team or player page named in its person list
of = lambda x: [i for i in D['items'] if x['id'] in [i['brand'], *i['person']]]
def plate(x):
    if x['logo']: return f'<span class="plate{"" if x.get("kind") == "Player" else " fit"}" style="--pb:{e(x["bg"] or "#111")}"><img src="{e(pic(x["logo"]))}" alt="{e(x["name"])}{"" if x.get("kind") == "Player" else " logo"}"></span>'
    n = x['name'].upper(); soon = 'PHOTO' if x.get('kind') == 'Player' else 'LOGO'
    return f'<span class="plate ph"><span><b{" class=lg" if len(n) > 8 else ""}>{e(n)}</b><small>{soon} COMING SOON</small></span></span>'
# shown on any brand or player with no items yet; goes away by itself once one is added
STICK = '<span class="stk">Update<br>coming<br>soon</span>'
def tile(x):
    n = len(of(x)); sub = x.get('sub')
    return (f'<a class="bt" href="{link(x["id"])}">{plate(x)}{"" if n else STICK}<h3>{e(x["name"])}</h3>' + (f'<small>{e(sub)}</small>' if sub else '')
            + (f'<small>{plural(n)}</small>' if n else '') + '</a>')
def group(t, d, xs):
    return f'<section class="bgrp"><h2 class="yrh"><span>{t}</span><small>{len(xs)}</small></h2><p class="bgd">{d}</p><div class="brands">{"".join(map(tile, xs))}</div></section>'
def hub():
    return ('<main class="hub"><div class="wrap"><h1>Peripherals</h1><p>' + INTRO + '</p>'
        + group('Brands', 'The companies that make the gear.', D['brands'])
        + group('Teams, players &amp; leagues', 'Teams, players and leagues that released their own collaborations.', D['people']) + '</div></main>')
def item(i):
    art = (f'<img src="{e(pic(i["img"]))}" alt="{e(i["name"])}" loading="lazy">' if i['img']
           else f'<svg viewBox="0 0 64 64" aria-hidden="true">{ICON[i["type"]]}</svg><small>Image coming soon</small>')
    facts = [('Released', i['date'] or 'To be confirmed')] + ([('Price', i['price'])] if i['price'] else []) + ([('Edition', i['run'])] if i['run'] else [])
    return (f'<article class="it" id="{e(i["id"])}"><div class="pic{" has" if i["img"] else ""}{" photo" if i.get("photo") else ""}">{art}</div><div class="tx"><p class="ty">{e(i["type"])}</p><h3>{e(i["name"])}</h3>'
        + (f'<p class="no">{e(i["note"])}</p>' if i['note'] else '') + '<dl>' + ''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k, v in facts) + '</dl></div></article>')
def page(x):
    its = of(x); gs = {}
    for i in sorted(its, key=lambda i: i['sort'], reverse=True): gs.setdefault(BRAND.get(i['brand'], i['brand']) if x.get('kind') else i['group'], []).append(i)
    made = 'Made with ' if x.get('kind') else ''
    head = (f'<div class="wrap bpage"><div>{plate(x)}</div><div><h1>{e(x["name"])}</h1><p>' + (e(x['sub']) + '<br>' if x.get('sub') else '')
        + (f'{plural(len(its))} so far.' if its else 'Releases are coming soon.') + f'</p><a class="back" href="{link("")}">‹ All peripherals</a></div></div>')
    return '<main>' + head + '<div class="wrap sets">' + ''.join(
        f'<section class="yr"><h2 class="yrh"><span>{made}{e(g)}</span><small>{plural(len(v))}</small></h2><div class="items">{"".join(map(item, v))}</div></section>' for g, v in gs.items()) + '</div></main>'
def crumbs(x):
    home = SITE + '/' if PREVIEW else '/'
    mid = f'<a href="{link("")}">Peripherals</a><span aria-hidden="true">›</span><span aria-current="page">{e(x["name"])}</span>' if x else '<span aria-current="page">Peripherals</span>'
    return f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">Home</a><span aria-hidden="true">›</span>{mid}</nav></div>'

# the shared look (head, header, footer) comes from tools/templates/section.html's styles, kept in shell.html
SHELL = open(os.path.join(HERE, 'shell.html'), encoding='utf-8').read()
def doc(x, body, extra=''):
    k = x['id'] if x else ''; name = (x['name'] + ' peripherals') if x else 'Peripherals'
    desc = f'{x["name"]} esports peripherals: {plural(len(of(x)))} with pictures, release dates and prices.'.replace('with pictures, ', 'with ') if x else INTRO
    url = SITE + '/peripherals/' + (k + '/' if k else '')
    out = SHELL
    for a, b in {'TITLE': e(name + ' | Collect Esports'), 'DESC': e(desc), 'URL': url, 'BODY': body, 'EXTRA': extra}.items(): out = out.replace('{{' + a + '}}', b)
    return out
views = [None] + D['brands'] + D['people']
if len({v['id'] for v in views if v}) != len(views) - 1: sys.exit('Two brands or players share an id')
if len({i['id'] for i in D['items']}) != len(D['items']): sys.exit('Two items share an id')
if PREVIEW:
    os.makedirs(os.path.join(PREVIEW, 'img'), exist_ok=True)
    body = ''.join(f'<div class="view" data-k="{x["id"] if x else "peripherals"}" data-t="{e(x["name"] if x else "Peripherals")}"{" hidden" if x else ""}>{crumbs(x)}{page(x) if x else hub()}</div>' for x in views)
    js = ("<script>{const vs=[...document.querySelectorAll('.view')];const go=()=>{const h=location.hash.slice(1),v=vs.find(x=>x.dataset.k===h)||vs[0];"
          "for(const x of vs)x.hidden=x!==v;scrollTo(0,0)};addEventListener('hashchange',go);go()}</script>")
    out = doc(None, body, js)
    top, rest = out.split('<body>')
    rest = re.sub(r'href="/peripherals/"', 'href="#peripherals"', rest); rest = re.sub(r'href="/(?!/)', f'href="{SITE}/', rest)
    out = top.replace('href="/img/logo.png"', 'href="img/logo.png"') + '<body>' + rest.replace('src="/img/logo.png"', 'src="img/logo.png"')
    open(os.path.join(PREVIEW, 'index.html'), 'w', encoding='utf-8').write(out)
    shutil.copy(os.path.join(ROOT, 'img/logo.png'), os.path.join(PREVIEW, 'img/logo.png'))
    if os.path.isdir(os.path.join(HERE, 'img')): shutil.copytree(os.path.join(HERE, 'img'), os.path.join(PREVIEW, 'img'), dirs_exist_ok=True)
else:
    for x in views:
        d = os.path.join(HERE, x['id']) if x else HERE; os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc(x, crumbs(x) + (page(x) if x else hub())))
        og.make(os.path.join(d, 'share.jpg'), x['name'] if x else 'Peripherals', (x.get('sub') or 'Esports peripherals') if x else 'Mice, keyboards, headsets, controllers and mousepads', os.path.join(ROOT, 'img/logo.png'),
                plate=(os.path.join(HERE, x['logo']), x['bg'] or '#111') if x and x['logo'] else None)
print(len(views), 'pages,', len(D['items']), 'items', '(preview)' if PREVIEW else '')
