"""Example only: how the Upper Deck Esports sets were built from upperdeckepack.com checklists (Dec 2026).
Paths assume the old workspace; adapt them before reusing."""
"""Add an Upper Deck e-Pack set (checklist.json + img/*.webp) to the site data.
usage: python3 udbuild.py <folder> <set id> <sheet letter> <name> <year> <category>"""
import json, os, re, sys
from PIL import Image

folder, SID, L, NAME, YEAR, CAT = sys.argv[1:7]
YEAR = int(YEAR)
SITE = '/home/claude/site'
d = json.load(open(f'{folder}/checklist.json'))

def short(s):
    s = re.sub(r'^(2017-18 Overwatch League: Inaugural Set|2020 Overwatch League Series \d|Overwatch League Season \d|\d{4}(?:-\d\d)? Call of Duty League)\s*', '', s)
    return s.strip(' :-') or s

def tier(s):
    t = s.lower()
    if 'printing plate' in t: return 'Printing Plates'
    if re.search(r'\binks?\b|inked|signed', t): return 'Autographs'
    if re.search(r'fragment|frag |relic|patch', t): return 'Memorabilia'
    if 'damascus' in t: return 'Damascus Parallel'
    if 'completionist' in t: return 'Completionist Parallel'
    if re.search(r'\bgold\b', t) and 'avatar' not in t: return 'Gold Parallel'
    if 's-tier' in t: return 'S-Tier Parallel'
    if 'a-tier' in t: return 'A-Tier Parallel'
    if 'platinum' in t: return 'Platinum Parallel'
    if t == 'base set variant': return 'Base Set'
    if 'legendary' in t: return 'Legendary Parallel'
    if 'epic' in t: return 'Epic Parallel'
    if 'crosslight' in t: return 'Crosslight Parallel'
    if re.search(r'variant|logo parallel', t): return 'Variants'
    if 'uncommon' in t: return 'Uncommon Parallel'
    if 'rare' in t: return 'Rare Parallel'
    if re.search(r'\bred\b', t): return 'Red Parallel'
    if 'parallel' in t: return 'Variants'
    if 'achievement' in t or 'avatar' in t: return 'Achievements'
    if re.match(r'(base set|maps|season \d highlights|team checklists?|\d{4} recall highlights)\b', t) or t.startswith('base set'):
        return 'Base Set'
    return 'Inserts'

secs = [short(s) for s in d['sections']]
uniq, pos = [], {}
for c in d['cards']:
    im = c['img'].replace('.jpg', '')
    if im and im not in pos and os.path.exists(f'{folder}/img/{im}.webp'):
        pos[im] = len(uniq); uniq.append(im)

W, H = 300, 420
for s in range((len(uniq) + 99) // 100):
    sh = Image.new('RGB', (W * 10, H * 10), (7, 7, 7))
    for k, im in enumerate(uniq[s * 100:(s + 1) * 100]):
        sh.paste(Image.open(f'{folder}/img/{im}.webp').convert('RGB').resize((W, H), Image.LANCZOS), ((k % 10) * W, (k // 10) * H))
    sh.save(f'{SITE}/img/s{L}{s:02d}.webp', quality=80, method=4)

rows, art = [], {}
for c in d['cards']:
    cid = 'ud-' + c['t']
    team = ((c['city'] + ' ') if c['city'] else '') + c['team']
    typ = secs[c['s']]
    rows.append([cid, SID, f"{NAME} {typ} #{c['n']} {c['p']}", c['p'], team, typ, tier(typ), None, YEAR, NAME, '', None, c['own'], c['o']])
    im = c['img'].replace('.jpg', '')
    if im in pos: art[cid] = [f"{L}{pos[im] // 100:02d}", pos[im] % 100]

cards = json.load(open(f'{SITE}/data/cards.json'))
cards = [r for r in cards if r[1] != SID] + rows
with open(f'{SITE}/data/cards.json', 'w') as f:
    f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in cards) + '\n]\n')
sets = json.load(open(f'{SITE}/data/sets.json'))
sets[SID] = {'name': NAME, 'category': CAT, 'year': YEAR, 'setName': NAME, 'brand': 'upper-deck-esports', 'order': 'checklist'}
json.dump(sets, open(f'{SITE}/data/sets.json', 'w'), ensure_ascii=False, indent=0)
ip = f'{SITE}/img/ud-index.json'
idx = json.load(open(ip)) if os.path.exists(ip) else {}
idx = {k: v for k, v in idx.items() if not str(v[0]).startswith(L)}
idx.update(art)
json.dump(idx, open(ip, 'w'))
from collections import Counter
print(SID, len(rows), 'cards', len(uniq), 'pictures', (len(uniq) + 99) // 100, 'sheets')
for t, n in Counter(r[6] for r in rows).most_common(): print(' ', t, n)
print('sections:', {s: tier(s) for s in secs if tier(s) in ('Inserts','Base Set')})
