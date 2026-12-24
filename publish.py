#!/usr/bin/python3
"""Daily job for poptapgames.com (run by LaunchAgent com.poptapgames.site).
1. git pull   2. build (publishes any guide whose date has arrived)   3. save visit numbers to growth/metrics.json
4. commit + push if anything changed   5. tell search engines (IndexNow) which pages changed.
"""
import os, subprocess, json, datetime, urllib.request, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
GH = os.path.expanduser('~/.local/bin/gh')
KEY = 'b7c1e94f2a6d4c08913e5fd27a40c6be'
os.chdir(ROOT)

def run(*a, check=False):
    r = subprocess.run(a, capture_output=True, text=True, timeout=180)
    if check and r.returncode:
        print('FAILED', a, r.stderr.strip()[:300]); sys.exit(1)
    return r

def gh(path):
    r = run(GH, 'api', path)
    try:
        return json.loads(r.stdout) if r.returncode == 0 else None
    except Exception:
        return None

def metrics():
    p = os.path.join(ROOT, 'growth', 'metrics.json')
    try:
        m = json.load(open(p))
    except Exception:
        m = {'days': {}, 'referrers': {}, 'paths': {}}
    for repo in ('poptapgames.github.io', 'swirlpop', 'stackpop', 'gempop'):
        v = gh('repos/poptapgames/%s/traffic/views' % repo)
        if v:
            for d in v.get('views', []):
                day = m['days'].setdefault(d['timestamp'][:10], {})
                old = day.get(repo, {'count': 0, 'uniques': 0})
                day[repo] = {'count': max(old['count'], d['count']), 'uniques': max(old['uniques'], d['uniques'])}
        for r in gh('repos/poptapgames/%s/traffic/popular/referrers' % repo) or []:
            old = m['referrers'].get(r['referrer'], 0)
            m['referrers'][r['referrer']] = max(old, r['count'])
        for r in gh('repos/poptapgames/%s/traffic/popular/paths' % repo) or []:
            path = r['path'].replace('/poptapgames.github.io', '') or '/'
            m['paths'][path] = max(m['paths'].get(path, 0), r['count'])
    m['checked'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    json.dump(m, open(p, 'w'), indent=1, sort_keys=True)

def indexnow(urls):
    if not urls:
        return
    body = json.dumps({'host': 'poptapgames.com', 'key': KEY, 'keyLocation': 'https://poptapgames.com/%s.txt' % KEY, 'urlList': urls}).encode()
    req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        print('IndexNow', urllib.request.urlopen(req, timeout=30).status, len(urls), 'urls')
    except Exception as e:
        print('IndexNow failed:', e)

run('git', 'pull', '-q', '--rebase', check=True)
b = run('/usr/bin/python3', 'build.py', check=True); print(b.stdout.strip())
changed = [u for u in open('growth/changed.txt').read().split('\n') if u.strip()]
metrics()
run('git', 'add', '-A')
if run('git', 'diff', '--cached', '--quiet').returncode:
    day = datetime.date.today().isoformat()
    run('git', 'commit', '-q', '-m', 'Daily build and numbers ' + day, check=True)
    run('git', 'push', '-q', check=True)
    print('pushed')
if '--all' in sys.argv:
    changed = [p for p in __import__('re').findall(r'<loc>(.*?)</loc>', open('sitemap.xml').read())]
indexnow(changed)
