#!/usr/bin/python3
"""Builds poptapgames.com from the files in src/.

Each src file starts with "key: value" lines, a blank line, then the HTML body.
  src/index.html            -> /index.html
  src/about.html            -> /about/index.html
  src/guides/<slug>.html    -> /guides/<slug>/index.html   (type: guide)
  src/games/<slug>.html     -> /games/<slug>/index.html    (type: game)
A guide with a date in the future is not published until that day.
Also writes sitemap.xml, feed.xml, robots.txt, llms.txt and 404.html.
Run:  python3 build.py      (no dependencies)
"""
import os, re, json, html, datetime, glob, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://poptapgames.com'
NAME = 'Pop Tap Games'
TODAY = datetime.date.today().isoformat()
INDEXNOW_KEY = 'b7c1e94f2a6d4c08913e5fd27a40c6be'

GAMES = [
    dict(slug='swirlpop', name='Swirlpop', emoji='🍭', color='#e0207f', btn='#ff3d9a',
         line='Tap the giant lollipop and build a candy empire.'),
    dict(slug='stackpop', name='Stackpop', emoji='💵', color='#167a3a', btn='#1f9d4d',
         line='Tap the giant $100 bill and build a fortune.'),
    dict(slug='gempop', name='Gempop', emoji='💎', color='#2340b8', btn='#2b4fd8',
         line="Tap the giant gem and fill a pharaoh's tomb with treasure."),
]

def esc(s): return html.escape(s, quote=True)

def read(path):
    raw = open(path, encoding='utf-8').read()
    head, _, body = raw.partition('\n\n')
    meta = {}
    for line in head.splitlines():
        k, _, v = line.partition(':')
        meta[k.strip()] = v.strip()
    rel = os.path.relpath(path, os.path.join(ROOT, 'src'))[:-5]
    meta['url'] = '/' if rel == 'index' else '/' + (rel[:-6] if rel.endswith('/index') else rel) + '/'
    meta['body'] = body
    meta.setdefault('type', 'page')
    meta.setdefault('date', TODAY)
    meta.setdefault('updated', meta['date'])
    return meta

def nice_date(d):
    y, m, dd = [int(x) for x in d.split('-')]
    return datetime.date(y, m, dd).strftime('%B ') + str(dd) + ', ' + str(y)

def games_grid():
    out = ['<div class="grid">']
    for g in GAMES:
        out.append(
            '<article class="card"><a href="/%(slug)s/"><img src="/assets/%(slug)s.jpg" width="1200" height="630" loading="lazy" '
            'alt="%(name)s, a free idle clicker game"></a><div class="cbody"><h3 style="color:%(color)s">%(emoji)s %(name)s</h3>'
            '<p>%(line)s</p><div class="row"><a class="btn" style="background:%(btn)s" href="/%(slug)s/">Play free</a>'
            '<a class="more" href="/games/%(slug)s/">About the game</a></div></div></article>' % g)
    out.append('</div>')
    return ''.join(out)

def guide_list(guides, limit=None):
    out = ['<ul class="posts">']
    for g in guides[:limit]:
        out.append('<li><a href="%s">%s</a><span>%s</span><p>%s</p></li>'
                   % (g['url'], esc(g['title']), nice_date(g['date']), esc(g['description'])))
    out.append('</ul>')
    return ''.join(out)

def faq_ld(body):
    qa = re.findall(r'<details>\s*<summary>(.*?)</summary>(.*?)</details>', body, flags=re.S)
    if not qa:
        return None
    strip = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': html.unescape(strip(q)),
         'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(strip(a))}} for q, a in qa]}

ORG = {'@type': 'Organization', 'name': NAME, 'url': SITE + '/', 'logo': SITE + '/assets/icon-512.png',
       'sameAs': ['https://poptapgames.itch.io', 'https://github.com/poptapgames']}

def page(meta, guides):
    url = SITE + meta['url']
    body = meta['body'].replace('{{games_grid}}', games_grid()) \
                       .replace('{{latest_guides}}', guide_list(guides, 4)) \
                       .replace('{{guides_list}}', guide_list(guides))
    image = SITE + '/assets/' + meta.get('image', 'swirlpop.jpg')
    ld = []
    crumbs = [('Home', SITE + '/')]
    if meta['type'] == 'guide':
        crumbs += [('Guides', SITE + '/guides/'), (meta['title'], url)]
        ld.append({'@context': 'https://schema.org', '@type': 'Article', 'headline': meta['title'],
                   'description': meta['description'], 'datePublished': meta['date'], 'dateModified': meta['updated'],
                   'image': image, 'mainEntityOfPage': url, 'author': ORG, 'publisher': ORG})
    elif meta['type'] == 'game':
        crumbs += [('Games', SITE + '/games/'), (meta['title'], url)]
        ld.append({'@context': 'https://schema.org', '@type': 'VideoGame', 'name': meta['game'],
                   'description': meta['description'], 'url': SITE + '/' + meta['game'].lower() + '/',
                   'image': image, 'genre': ['Idle game', 'Clicker game', 'Incremental game'],
                   'gamePlatform': ['Web browser', 'Android', 'iOS', 'Windows', 'macOS', 'ChromeOS'],
                   'applicationCategory': 'Game', 'operatingSystem': 'Any', 'playMode': 'SinglePlayer',
                   'inLanguage': 'en', 'isAccessibleForFree': True,
                   'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
                   'author': ORG, 'publisher': ORG})
    elif meta['url'] == '/':
        ld.append(dict({'@context': 'https://schema.org'}, **ORG))
        ld.append({'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE + '/'})
        ld.append({'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Pop Tap Games', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': g['name'], 'url': SITE + '/' + g['slug'] + '/'}
            for i, g in enumerate(GAMES)]})
    else:
        crumbs.append((meta['title'], url))
    if len(crumbs) > 1:
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    f = faq_ld(body)
    if f:
        ld.append(f)
    crumb_html = ''
    if len(crumbs) > 1:
        crumb_html = '<nav class="crumbs" aria-label="Breadcrumb">' + ' › '.join(
            '<a href="%s">%s</a>' % (u.replace(SITE, '') or '/', esc(n)) for n, u in crumbs[:-1]) + '</nav>'
    byline = ''
    if meta['type'] == 'guide':
        byline = '<p class="byline">By Pop Tap Games · Updated <time datetime="%s">%s</time></p>' % (meta['updated'], nice_date(meta['updated']))
    h1 = '' if meta.get('h1') == 'none' else '<h1>%s</h1>' % esc(meta.get('h1', meta['title']))
    wide = ' wide' if meta.get('wide') else ''
    title = meta['title'] if meta['url'] == '/' else meta['title'] + ' | ' + NAME
    return '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="%(ogtype)s"><meta property="og:site_name" content="Pop Tap Games">
<meta property="og:title" content="%(ogtitle)s"><meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s"><meta property="og:image" content="%(image)s">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icon-192.png"><link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="alternate" type="application/rss+xml" title="Pop Tap Games guides" href="/feed.xml">
<link rel="preload" href="/assets/fredoka.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<meta name="theme-color" content="#7b3ff2">
%(ld)s
</head><body>
<header class="top"><a class="brand" href="/">Pop Tap <b>Games</b></a>
<nav><a href="/games/">Games</a><a href="/guides/">Guides</a><a href="/about/">About</a></nav></header>
<main class="wrap%(wide)s">%(crumbs)s%(h1)s%(byline)s
%(body)s
</main>
<footer><p><a href="/swirlpop/">Swirlpop</a> · <a href="/stackpop/">Stackpop</a> · <a href="/gempop/">Gempop</a></p>
<p><a href="/guides/">Guides</a> · <a href="/about/">About</a> · <a href="/privacy/">Privacy</a> · <a href="/feed.xml">RSS</a> · <a href="https://poptapgames.itch.io">itch.io</a></p>
<p>© 2026 Pop Tap Games</p></footer>
</body></html>
''' % dict(title=esc(title), ogtitle=esc(meta['title']), desc=esc(meta['description']), url=url, image=image,
           ogtype='article' if meta['type'] == 'guide' else 'website', wide=wide,
           ld='\n'.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld),
           crumbs=crumb_html, h1=h1, byline=byline, body=body)

def write(rel, text):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    if old != text:
        open(p, 'w', encoding='utf-8').write(text)
        return True
    return False

def main():
    metas = [read(p) for p in sorted(glob.glob(os.path.join(ROOT, 'src', '**', '*.html'), recursive=True))]
    for m in metas:
        for k in ('title', 'description'):
            if not m.get(k):
                sys.exit('Missing %s in %s' % (k, m['url']))
        if len(m['description']) > 165:
            sys.exit('Description over 165 characters in %s' % m['url'])
    live = [m for m in metas if m['date'] <= TODAY]
    held = [m for m in metas if m['date'] > TODAY]
    guides = sorted([m for m in live if m['type'] == 'guide'], key=lambda m: m['date'], reverse=True)
    # remove pages that are no longer in src (only inside folders this script owns)
    keep = set(m['url'] for m in live)
    for folder in ('guides', 'games'):
        for d in glob.glob(os.path.join(ROOT, folder, '*', '')):
            if '/' + os.path.relpath(d, ROOT).strip('/') + '/' not in keep:
                shutil.rmtree(d)
    changed = []
    for m in live:
        rel = 'index.html' if m['url'] == '/' else m['url'].strip('/') + '/index.html'
        if write(rel, page(m, guides)):
            changed.append(SITE + m['url'])
    # sitemap
    urls = [(SITE + m['url'], m['updated']) for m in live]
    urls += [(SITE + '/' + g['slug'] + '/', None) for g in GAMES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in sorted(urls):
        sm.append('<url><loc>%s</loc>%s</url>' % (u, '<lastmod>%s</lastmod>' % d if d else ''))
    sm.append('</urlset>')
    write('sitemap.xml', '\n'.join(sm) + '\n')
    # feed
    items = ''.join('<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description></item>'
                    % (esc(g['title']), SITE + g['url'], SITE + g['url'],
                       datetime.datetime.strptime(g['date'], '%Y-%m-%d').strftime('%a, %d %b %Y 12:00:00 GMT'), esc(g['description']))
                    for g in guides[:20])
    write('feed.xml', '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Pop Tap Games guides</title>'
          '<link>%s/guides/</link><description>Guides and tips for free idle clicker games.</description>%s</channel></rss>\n' % (SITE, items))
    write('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /growth/\n\n'
          '# AI assistants and AI search are welcome to read and quote this site.\n'
          + ''.join('User-agent: %s\nAllow: /\n\n' % b for b in
                    ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User',
                     'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'Bingbot', 'CCBot'])
          + 'Sitemap: %s/sitemap.xml\n' % SITE)
    # llms.txt: a plain summary for AI assistants
    ll = ['# Pop Tap Games', '',
          '> Pop Tap Games is an indie studio that makes free idle clicker games you play in a web browser. '
          'No download, no sign-up, no ads. The games work on phones, tablets, Chromebooks and computers, save on the device, '
          'and keep working offline after the first load.', '', '## Games', '']
    for g in GAMES:
        ll.append('- [%s](%s/%s/): %s Free browser game. About page: %s/games/%s/' % (g['name'], SITE, g['slug'], g['line'], SITE, g['slug']))
    ll += ['', '## Guides', '']
    for g in guides:
        ll.append('- [%s](%s%s): %s' % (g['title'], SITE, g['url'], g['description']))
    ll += ['', '## Facts', '',
           '- Price: free. No in-app purchases and no ads as of %s.' % TODAY,
           '- Platforms: any modern web browser. Can be added to a phone home screen as an app.',
           '- Genre: idle game, clicker game, incremental game, tapper.',
           '- Saves: stored on the player\'s own device. No account is needed.',
           '- Website: %s/' % SITE, '']
    write('llms.txt', '\n'.join(ll))
    write(INDEXNOW_KEY + '.txt', INDEXNOW_KEY)
    write('404.html', page(dict(title='Page not found', description='That page does not exist. Head back to Pop Tap Games.',
                                url='/404.html', type='page', date=TODAY, updated=TODAY,
                                body='<p>That page does not exist.</p><p><a class="btn" href="/">Back to the games</a></p>'), guides)
          .replace('<link rel="canonical" href="%s/404.html">' % SITE, '<meta name="robots" content="noindex">'))
    json.dump({'built': TODAY, 'live': len(live), 'guides': len(guides), 'held': [dict(url=m['url'], date=m['date']) for m in held],
               'pages': [dict(url=m['url'], title=m['title'], type=m['type'], date=m['date'], updated=m['updated']) for m in live]},
              open(os.path.join(ROOT, 'growth', 'site.json'), 'w'), indent=1)
    open(os.path.join(ROOT, 'growth', 'changed.txt'), 'w').write('\n'.join(changed))
    print('%d pages live, %d guides, %d waiting for their date, %d changed' % (len(live), len(guides), len(held), len(changed)))

if __name__ == '__main__':
    main()
