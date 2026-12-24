# Pop Tap Games growth playbook

This file is the standing plan for growing poptapgames.com through search (SEO) and AI answers (AEO/GEO).
Whoever runs the weekly growth tick (a person or an AI agent) reads this file first, follows it, and improves it.

## Goal
Anyone looking for a free game to play in a browser, especially idle clicker games, finds Swirlpop, Stackpop or Gempop.

## What actually works (and what we refuse to do)
1. **Useful pages that answer one real question each.** One page, one question, the answer in the first two sentences.
2. **Facts a machine can lift.** Short answer box at the top (`<p class="answer">`), tables, numbered steps, and `<details>` questions (build.py turns these into FAQ data).
3. **Honest, checkable claims only.** Every game fact must come from the game's own source code (repos poptapgames/swirlpop, stackpop, gempop, file index.html). Never invent numbers, reviews, awards, player counts or quotes.
4. **Slow and steady.** 1 new guide a week, 2 at most. Refresh old pages when facts change. Never bulk-publish.
5. **Links earned honestly.** Our own profiles (itch.io, Game Jolt, GitHub), real directory submissions, real replies where we are the answer. No bought links, no link farms, no fake accounts, no comment spam, no fake reviews, no posting as if we were a player.
6. **No brand names of other companies' games or products** in titles, tags or copy. Describe game types instead.
7. **Never promise school devices are unblocked.** Never tell kids to play during lessons.
8. Everything stays free. No paid tools.

## Site map of topics (hub and spokes)
- Hub A: the three games (`/games/<slug>/` info pages, the games themselves at `/<slug>/`).
- Hub B: "what is" explainers for the genre (idle, clicker, incremental, prestige, offline earnings).
- Hub C: "games to play when..." pages (bored, Chromebook, offline, no download, short breaks, one hand).
- Hub D: per-game depth (tips, every maker, perks ranked, awards list, fastest first reset).
Every new page links to its hub, to at least one game, and to one sibling guide. Every hub page links back down.

## How to publish a page
1. Add `src/guides/<slug>.html`. First lines are `key: value` (title, description of at most 165 characters, `type: guide`, `date: YYYY-MM-DD`, `image:` one of swirlpop.jpg / stackpop.jpg / gempop.jpg), then a blank line, then the HTML body. Copy the shape of an existing guide.
2. A future `date` holds the page back until that day.
3. Run `python3 build.py`. It must print a summary and no error.
4. Commit everything (src and the generated files) and push to `main`. GitHub Pages publishes in about a minute.
5. Add a line to `growth/log.md`.
Use `{{games_grid}}` to drop in the three game cards.

## Writing rules
- Plain words, short sentences, a 12-year-old should follow it. American spelling.
- Title under 60 characters where possible, and it should be the question people type.
- 500 to 1,000 words. Longer only when a table or list needs it.
- At least 3 `<details>` questions at the end, each answer able to stand alone.
- No hype words, no "ultimate", no fake urgency.

## Weekly tick (do these in order)
1. **Health.** Check https://poptapgames.com/ , /sitemap.xml, /llms.txt and each guide return 200.
2. **Measure.** Read `growth/metrics.json` if present (visits, top pages, referrers, saved by the Mac job). Note what grew and what did not in the log.
3. **Learn.** Pages with visits: add a sibling page on a nearby question and link them. Pages with none after 6 weeks: improve the title and first answer, or merge into a stronger page.
4. **Write.** Take the top item from the backlog below, write it, set its date so that no more than 2 guides go live in any 7 days.
5. **Refresh.** If a game changed, update its facts on `/games/<slug>/` and its tips guide, and bump `updated:`.
6. **Log.** Append to `growth/log.md`: date, what was published, what was learned, what changed in this playbook.
7. **Improve this file.** Reorder the backlog by what the numbers say. Add new ideas at the bottom. Remove what does not work.

## Backlog (top first)
1. Swirlpop: every perk ranked, and which to buy first
2. Stackpop: every perk ranked, and which to buy first
3. Gempop: every perk ranked, and which to buy first
4. Idle game vs clicker game vs incremental game: what is the difference
5. How offline earnings work in idle games
6. Free games you can play with one hand
7. Free browser games for short breaks (5 minutes or less)
8. Swirlpop awards: the full list and how to earn each one (read the award list from the source)
9. Stackpop awards: the full list
10. Gempop awards: the full list
11. How to add a web game to your phone home screen (iPhone and Android)
12. What does "per second" mean in idle games, and how to raise it
13. Free games with no ads and no sign-up
14. Critical taps explained
15. Swirlpop vs Stackpop vs Gempop: which should you play

## Off-site list (owner or control session does these; the weekly agent only reminds)
- [x] poptapgames.com live, HTTPS, sitemap, robots, llms.txt, IndexNow key
- [ ] Google Search Console: verify site, submit sitemap
- [ ] Bing Webmaster Tools: import from Search Console
- [ ] itch.io and Game Jolt game pages link to poptapgames.com
- [ ] GitHub org profile and repo home pages point to poptapgames.com
- [ ] CrazyGames submission (opens to new developers 2027-01-10)
- [ ] Y8 submission (their portal was broken on 2026-12-23, retry)
- [ ] Free web game directories that accept self-submissions (check each one's rules first)
- [ ] One honest launch post on Reddit r/incremental_games once the account is old enough (their rules: 1 self-promo per 30 days, AI use must be disclosed)
