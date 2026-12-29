# Collect Esports website: guide for Claude

Read this whole file before doing anything in this repo. It is the rulebook for every chat that works on
collectesports.com. The owner (the user) runs the Collect Esports brand and works with Kolex. They have confirmed
the rights to the card data and pictures used here.

## The golden rules

1. **Preview first, live only on command.** Show every change in a preview. Push to GitHub (which makes it live)
   only when the user types **PUSH THE BUTTON CLAUDE** (they sometimes type "PUSH THE BETTON CLAUDE"; it means the
   same). Any other message, however urgent, is not a go-ahead to push.
2. **One section per chat.** Each chat works on one section and changes only that section's files (see the table).
   Shared files (the header/nav, the home page) are changed only when the user asks for it, and then in every page
   that carries them.
3. **Pull before you work and right before you push.** Other chats push too: `git pull --ff-only` keeps their
   work. Never force-push, never rewrite history, never delete another section's files.
4. **Never put secrets in chat or in the repo.** No passwords, tokens or FTP details.
5. **Ask before changing the site's structure or speed setup.** The user declined a speed restructure (per-set
   sheets, thumbnails, splitting cards.json). Don't redo it unasked.

## Sections and who owns what

| Section | Live address | Files this section's chat may change |
|---|---|---|
| Trading Cards | `/`, `/trading-cards/`, `/kolex/`, `/brands/…`, `/sets/…`, `/games/…`, `/search/` | `source/`, `img/`, and everything `tools/build.py` writes (`index.html`, `404.html`, `data/`, `sets/`, `brands/`, `og/`, `trading-cards/`, `kolex/`, `search/`, `games/`, `sitemap.xml`, `robots.txt`) |
| Peripherals | `/peripherals/` | `peripherals/` only |
| Jerseys | `/jerseys/` | `jerseys/` only |
| Coins | `/coins/` | `coins/` only |

Shared, change only when asked: `tools/templates/section.html` (the shared look of section pages), `tools/og.py`,
`tools/fonts/`, `CNAME`, `GUIDE.md`. The home page and main nav live in `source/index.html` (Trading Cards chat
builds them). If the nav changes, update `source/index.html` **and** every section's `index.html`.

## Folder map

```
CNAME, .nojekyll          GitHub Pages settings (domain collectesports.com). Don't touch.
GUIDE.md                  this file
source/index.html         EDITABLE Trading Cards site (one-page app, works as the preview)
source/data/cards.json    EDITABLE all cards
source/data/sets.json     EDITABLE all sets
img/                      ALL pictures, one copy, used by the preview and the live site
tools/build.py            builds the live Trading Cards pages from source/
tools/og.py               makes 1200x630 link-preview images
tools/new_section.py      makes a "coming soon" page for a new section (once)
tools/templates/          shared page template for sections
tools/examples/           scripts from past imports, for reference
peripherals/ jerseys/ coins/   each section: index.html, share.jpg, data/items.json
(everything else at the top level is BUILT output: don't edit by hand, edit source/ and rebuild)
```

## Starting a chat

1. Add the repo to the session with push access: owner `CollectEsports`, repo `collectesports-site`.
2. Clone it (shallow is fine: `git clone --depth=50`), then `git pull --ff-only` whenever you resume.
3. Tell the user what's in the section now, then wait for their request.

## Previews

- **Trading Cards** has a standing preview artifact: slug `322d3657-3358-4c07-bf53-00c394f878e0`, title
  "Collect Esports set lists". It is shared **public**, so every publish must pass `shared_live: "public"` and
  `artifact_title: "Collect Esports set lists"`. Publish with `publish_files` in `patch` mode: `index.html` from
  `source/index.html`, `data/*.json` from `source/data/`, and any changed `img/…` files. Max 64 MB per call: split
  big picture uploads into several calls.
- **Other sections**: create your own preview artifact the first time (it starts private) from the section's
  `index.html` plus the `img/` files it uses, and reuse it. Note its slug in this file under "Preview artifacts".
- In the preview the Trading Cards app uses `#` addresses (`#set-cs-2025-undisputed`); the live site uses clean
  addresses (`/sets/cs-2025-undisputed/`). `source/index.html` handles both (`window.CE_CLEAN` is set by the build).
- `source/index.html` contains preview-only parts the build strips: the phone-preview button between
  `<!--preview-only-->` markers, the `#export` route, and the logo at `/_blob/6fd51b…` (becomes `img/logo.png`).

### Trading Cards preview limits (read before publishing to it)

The Trading Cards preview is nearly full: at most 512 files and 256 MB in all (501 files and about 250 MB on
29 Dec 2026). The live site has no such limits. To make room, the preview differs from the repo:
- Picture sheets with the letters e, m, n, u and v are stored **two sheets per file**, slightly more compressed:
  `img/pv<letter>NN.webp` holds sheet 2×NN in its top half and sheet 2×NN+1 in its bottom half. Example:
  `se00` + `se01` = `img/pve00.webp`. The preview does not have `img/s<letter>NN.webp` for these letters.
- The preview's `index.html` has extra code to read those files (in `artHTML` and in the PDF's `sheet` function).
- It also carries the Contributors menu link, home tile and picture, which are not in this repo yet.

So **do not publish `source/index.html` straight over the preview's `index.html`**: pictures and the Contributors
changes would disappear. Read the preview's current `index.html`, make the same change in it as in `source/index.html`,
and publish that. Data files and new pictures are published as before. `img/s…` and `source/` in the repo stay
in the normal format: never copy `pv…` files or that extra code into them.
A new set with many pictures will not fit: ask the user about a second preview for new sets first.

### Preview artifacts

| Section | Artifact slug |
|---|---|
| Trading Cards | `322d3657-3358-4c07-bf53-00c394f878e0` (public) |
| Peripherals | `d9bb738c-e746-4e3a-9263-e6ba1fafd757` (private) |
| Jerseys | not made yet |
| Coins | not made yet |

## Pushing live (only after PUSH THE BUTTON CLAUDE)

Trading Cards chat:
```
git pull --ff-only
python3 tools/build.py            # stops with an error if it would change another section
git status --short                # check only Trading Cards files changed
git add -A && git commit -m "<what changed>"
git -c push.negotiate=true push origin main
```
Section chats:
```
git pull --ff-only
git status --short                # check only your section's folder changed
git add <section>/ && git commit -m "<Section>: <what changed>"
git -c push.negotiate=true push origin main
```
If the push is rejected because someone else pushed first: `git pull --rebase`, check, push again. GitHub Pages
updates in a minute or two. Tell the user a hard refresh (Ctrl+Shift+R / Cmd+Shift+R) shows the new version, and
that X/Twitter caches link previews for days (test with `?v=2` on the link).

## Trading Cards reference

**cards.json** rows: `[id, set, name, player, team, type, rarity, circ, year, setName, from, also, copies, ord]`.
`type` is the card category, `rarity` the tier used for section dividers, `circ` the circulation (number or null),
`from` the original set for cards moved into another set (e.g. Achievements, Promo Signatures).

**sets.json** entries: `{name, category, year, setName, brand, box, boxes?, order:'checklist'|'number',
groupBy:'year'|'release', rarOrder:[highest tier first …], noYear, parent?}`. `brand` missing = Kolex.

**Brands** are the `BRANDS` array in `source/index.html`: `{id, g:'p'|'o', name, logo, bg, fit, secs?}`.
`g:'p'` = card publishers, `g:'o'` = esports organisations. `secs` orders sections on the brand page.

**Games** are the `GAMES` array in `source/index.html`: `{id, name, c, cats, sets?, not?, multi?}`. A set belongs to a
game through its `category` (`cats`); `sets` adds single sets, `not` leaves sets out of the game (they stay on their
brand page). `c` is the tile colour. Give every new category a game. `tools/build.py` reads this array and writes
`/games/` and `/games/<id>/`, so keep each entry on one line in the same key order. The user asked to keep Rewards and
Event Collector Cards out of Counter-Strike, and Blue Rising Promo out of Multi-game.

**Pictures** are 10x10 sprite sheets of 240x336 cells, webp. Kolex: `img/sNN.webp` indexed by `img/index.json`.
Everyone else: `img/s<letter>NN.webp` indexed by `img/ud-index.json` (`id: [sheet without the leading s, cell]`).
Letters used: u, v, w, x, y, z (Upper Deck), g (Gentle M8s), i (Glorious Soul IVL), r (Riot), b (Blue Rising),
d (Disguised), k (Dplus KIA), t (Teleca), e (Buffun EWC 2026), m and n (1Play M7 Super and Elite). Pick an unused letter for a new brand. Boxes go in `img/box/<set id>.webp`
(transparent background), brand logos in `img/brands/<id>.webp`.
Don't recompress the Kolex sheets: they are already as small as they can go without blur.

**Rarity colours** are CSS classes `.r-<slug of the rarity>` setting `--rc`. Add one for each new tier.

**Display rules the user asked for**:
- Kolex cards show the team on its own line under the card type.
- Any rarity containing "Signature" shows as "Signature Series" on the card square (dividers keep the full name).
- Rival, Duo, Duos and Trios Signatures show the tier as the title and the player names underneath.
- Upper Deck cards don't show copies. All Upper Deck achievement cards live in the Achievements set, grouped by
  release and tier. Inkcredible cards live in Call of Duty League "Promo Signatures".
- Cards with no picture use a branded "Image coming soon" placeholder (a brand's own placeholder design where
  one exists, like Dplus KIA's).
- Exact player or team searches show only that player's or team's cards, and the filters narrow to the results.

**Getting pictures from websites**: the workspace can't reach most sites. Use Claude in Chrome on sites the user
names: collect the pictures in the page, zip them in the page, and save to the user's Downloads with a click on a
button you add; the user then attaches the zip. Only use sites the user names.

**Never** write to the user's friend's original Kolex card-manager artifact: this site started as a copy of it.

## Section pages (Peripherals, Jerseys, Coins)

Each starts as a "coming soon" page made by `tools/new_section.py`, with:
- `index.html`: the page (shared header, nav and footer; its own content in `<main>`)
- `share.jpg`: its link-preview image (remake with `tools/og.py` when the page changes)
- `data/items.json`: `{section, title, items: []}`, the section's own data

The section's chat decides with the user how it grows. Keep the shared look (fonts Anton + Rajdhani, gold
`#F5B21A` on near-black, the header, nav and footer). Use only paths under `/<section>/` and shared `img/` files.
