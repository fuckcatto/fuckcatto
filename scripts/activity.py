"""Refresh public repo statistics. No private data or credentials."""
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape
import json
repos=[]
for page in range(1,11):
    req=Request(f'https://api.github.com/users/fuckcatto/repos?type=owner&per_page=100&page={page}',headers={'Accept':'application/vnd.github+json','User-Agent':'catto-profile'})
    with urlopen(req,timeout=20) as res: batch=json.load(res)
    if not isinstance(batch,list): raise ValueError('Unexpected API response')
    repos.extend(r for r in batch if not r.get('private') and not r.get('fork') and r.get('name','').lower()!='fuckcatto')
    if len(batch)<100: break
else: raise ValueError('Too many pages')
count=len(repos); stars=sum(r.get('stargazers_count',0) for r in repos)
latest=max(repos,key=lambda r:r.get('pushed_at') or '') if repos else None
last=escape((latest['name'][:25]+' / '+(latest.get('pushed_at') or '')[:10]) if latest else 'No public project yet')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="116" viewBox="0 0 920 116"><rect x=".5" y=".5" width="919" height="115" rx="18" fill="#101115" stroke="#30323a"/><g font-family="monospace" font-size="11" fill="#9b9da5" letter-spacing="1"><text x="23" y="28" fill="#d5fa74">PUBLIC REPOSITORY SIGNAL</text><text x="23" y="92">OWNED / NON-FORK PROJECTS</text><text x="320" y="92">STARS / PUBLIC PROJECTS</text><text x="615" y="92">LATEST PUBLIC PUSH</text></g><g font-family="system-ui,sans-serif" font-size="29" font-weight="650" fill="#f3f2ec"><text x="23" y="66">{count}</text><text x="320" y="66">{stars}</text><text x="615" y="64" font-size="15">{last}</text></g><path d="M290 34V92M585 34V92" stroke="#30323a"/></svg>'''
(Path(__file__).resolve().parents[1]/'assets/activity.svg').write_text(svg)
