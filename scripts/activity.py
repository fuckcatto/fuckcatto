"""Refresh selected public repository commit history; no private data or tokens."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from xml.sax.saxutils import escape
import json,re
ROOT=Path(__file__).resolve().parents[1]
PROJECTS=[('Frame-ascii','frame/'),('softreset','softreset'),('Soundmap','Quietmap')]
data=[]
for repo,title in PROJECTS:
    url=f'https://api.github.com/repos/fuckcatto/{repo}/commits?per_page=12'
    with urlopen(Request(url,headers={'User-Agent':'catto-public-profile','Accept':'application/vnd.github+json'}),timeout=20) as res: commits=json.load(res)
    hashes=[c['sha'] for c in commits]
    if not hashes or not all(re.fullmatch(r'[a-f0-9]{40}',h) for h in hashes): raise ValueError('Invalid commit response')
    data.append((repo,title,hashes))
for theme,bg,ink,dim,line,accent in [('dark','#111214','#f4f2ed','#8e8d87','#353637','#ff7448'),('light','#f5f3ee','#171717','#62625e','#d8d5ce','#c44020')]:
    def mono(x,y,s,size,c,extra=''):
        return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{c}" {extra}>{escape(s)}</text>'
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="158" viewBox="0 0 900 158"><style>@media(prefers-reduced-motion:reduce){{.anim{{display:none}}}}</style><rect width="900" height="158" rx="6" fill="{bg}"/><path d="M0 32H900" stroke="{line}"/>'
    s+=mono(20,21,'PUBLIC COMMIT HISTORY',11,ink)+mono(880,21,'LATEST 12 / PROJECT',11,dim,'text-anchor="end"')
    for i,(_,title,hashes) in enumerate(data):
        y=59+i*37
        s+=f'<text x="20" y="{y+4}" font-family="Arial, sans-serif" font-size="16" font-weight="700" fill="{ink}">{escape(title)}</text><path d="M190 {y}H624" stroke="{line}"/>'
        for j,h in enumerate(reversed(hashes)):
            x=190+j*39
            color=accent if j==len(hashes)-1 else ink
            s+=f'<rect x="{x-4}" y="{y-4}" width="8" height="8" fill="{color}" rx="1"/>'
        s+=f'<g class="anim"><rect x="186" y="{y-7}" width="14" height="14" stroke="{accent}" fill="none" rx="2"><animateTransform attributeName="transform" type="translate" values="0 0;{39*(len(hashes)-1)} 0;{39*(len(hashes)-1)} 0" keyTimes="0;.75;1" dur="{4.8+i*.7}s" repeatCount="indefinite"/></rect></g>'
        s+=mono(650,y+4,hashes[0][:7],12,accent)+mono(880,y+4,'← latest',10,dim,'text-anchor="end"')
    (ROOT/'assets'/f'commits-{theme}.svg').write_text(s+'</svg>',encoding='utf-8')
path=ROOT/'README.md'
text=path.read_text(encoding='utf-8')
links=' · '.join(f'[{title} · {hashes[0][:7]}](https://github.com/fuckcatto/{repo}/commit/{hashes[0]})' for repo,title,hashes in data)
updated,n=re.subn(r'<!-- latest:begin -->.*?<!-- latest:end -->',lambda m:'<!-- latest:begin -->\n<sub>Latest revisions: '+links+'</sub>\n<!-- latest:end -->',text,flags=re.S)
if n!=1: raise ValueError('Missing or duplicate update marker')
path.write_text(updated,encoding='utf-8')
