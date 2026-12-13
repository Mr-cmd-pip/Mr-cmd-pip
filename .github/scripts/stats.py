"""Writes assets/stats.svg from the GitHub API (public, non-fork repos). Stdlib only."""
import json, os, urllib.request, html
U = 'Mr-cmd-pip'; T = os.environ['GITHUB_TOKEN']
def api(path, body=None):
    r = urllib.request.Request('https://api.github.com' + path, json.dumps(body).encode() if body else None, {'Authorization': f'Bearer {T}', 'User-Agent': 'stats'})
    return json.load(urllib.request.urlopen(r))
repos = [r for r in api(f'/users/{U}/repos?per_page=100&type=owner') if not r['fork']]
langs = {}
for r in repos:
    for k, v in api(f'/repos/{U}/{r["name"]}/languages').items(): langs[k] = langs.get(k, 0) + v
q = {'query': 'query{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions}}}}' % U}
contrib = api('/graphql', q)['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions']
tot = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
cols = ['#A855F7', '#8B5CF6', '#C4B5FD', '#6D28D9', '#E9D5FF', '#49345F']
F = "font-family=\"ui-monospace,Menlo,Consolas,monospace\""
s = f'<rect width="900" height="230" fill="#0D1117"/><rect x="2" y="2" width="896" height="226" rx="10" fill="#1C1628" stroke="#49345F" stroke-width="3"/>'
for i, (n, v) in enumerate([('PUBLIC REPOS', len(repos)), ('CONTRIBUTIONS, LAST YEAR', contrib), ('LANGUAGES USED', len(langs))]):
    x = 30 + i * 290
    s += f'<text x="{x}" y="52" {F} font-size="14" fill="#A1A1AA">{n}</text><text x="{x}" y="92" {F} font-size="38" font-weight="700" fill="#C4B5FD">{v}</text>'
x = 30
for i, (n, v) in enumerate(top):
    w = max(4, round(840 * v / tot)); s += f'<rect x="{x}" y="124" width="{w}" height="14" fill="{cols[i]}"/>'; x += w
for i, (n, v) in enumerate(top):
    lx, ly = 30 + (i % 3) * 290, 170 + (i // 3) * 26
    s += f'<rect x="{lx}" y="{ly-11}" width="12" height="12" fill="{cols[i]}"/><text x="{lx+20}" y="{ly}" {F} font-size="14" fill="#F0EDF5">{html.escape(n)} {100*v/tot:.1f}%</text>'
open('assets/stats.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 230" width="900" height="230" role="img" aria-label="GitHub activity: {len(repos)} public repositories, {contrib} contributions in the last year, and code distribution by language"><title>GitHub activity</title>{s}</svg>')
