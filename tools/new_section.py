"""Create a "coming soon" page for a section. Run once per section, from the repo root:
    python3 tools/new_section.py peripherals
It writes <slug>/index.html, <slug>/share.jpg and an empty <slug>/data/items.json.
It refuses to overwrite a section that already exists unless you pass --force.
After that, the section belongs to its own chat: edit its files directly, never through this script."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__)); import og
ICONS = {
 'peripherals': '<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="20" y="8" width="24" height="44" rx="12" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M32 8v14M20 24h24" stroke="currentColor" stroke-width="3.5"/><rect x="29.5" y="13" width="5" height="7" rx="2.5" fill="currentColor"/></svg>',
 'jerseys': '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M23 9l-13 7-4 15 8 3 2-6v27h32V28l2 6 8-3-4-15-13-7c-1 5-5 8-9 8s-8-3-9-8z" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linejoin="round"/><path d="M27 33h10M32 33v12" stroke="currentColor" stroke-width="3.5" stroke-linecap="round"/></svg>',
 'coins': '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="22" fill="none" stroke="currentColor" stroke-width="3.5"/><circle cx="32" cy="32" r="15" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="3 3"/><path d="M32 22l3 6.5 7 .8-5.2 4.7 1.5 7L32 37.5 25.7 41l1.5-7-5.2-4.7 7-.8z" fill="currentColor"/></svg>'}
INFO = {
 'peripherals': ('Peripherals', 'Esports mice, keyboards, headsets and other gear used by pros and teams. This section is on its way.'),
 'jerseys': ('Jerseys', 'Team jerseys, kits and player-issue shirts from across esports. This section is on its way.'),
 'coins': ('Coins', 'Collectible esports coins and tokens. This section is on its way.')}
slug = sys.argv[1]; force = '--force' in sys.argv
title, desc = INFO[slug]
if os.path.exists(os.path.join(slug, 'index.html')) and not force:
    sys.exit(f'{slug}/ already exists. It belongs to its own chat now; edit its files directly.')
t = open(os.path.join(os.path.dirname(__file__), 'templates', 'section.html'), encoding='utf-8').read()
t = t.replace('{{TITLE}}', title).replace('{{DESC}}', desc).replace('{{SLUG}}', slug).replace('{{ICON}}', ICONS[slug])
for s in INFO: t = t.replace('{{CUR_%s}}' % s, ' aria-current="page"' if s == slug else '')
os.makedirs(os.path.join(slug, 'data'), exist_ok=True)
open(os.path.join(slug, 'index.html'), 'w', encoding='utf-8').write(t)
p = os.path.join(slug, 'data', 'items.json')
if not os.path.exists(p):
    json.dump({'section': slug, 'title': title, 'items': []}, open(p, 'w'), indent=2)
og.make(os.path.join(slug, 'share.jpg'), title, 'Coming soon', 'img/logo.png', None)
print('created', slug)
