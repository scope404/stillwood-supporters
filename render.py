"""Build the display file without overwriting the seller's verified source."""
from pathlib import Path
import json, unicodedata, re, urllib.request, datetime
URL='https://stillwood-tips.130-61-124-224.sslip.io/pending.json'
def merge(base,cut,report):
    if type(report.get('since'))!=int or report['since']!=cut:raise ValueError('stale audit')
    head,*lines=base.splitlines()
    if not head.startswith('SW1|'):raise ValueError('header')
    if not isinstance(report['rows'],list) or len(report['rows'])>4096:raise ValueError('rows')
    totals={}
    for line in lines:
        n,label=line.split('|')
        totals[label]=int(n)
    pending=set()
    for label,q in report['rows']:
        if type(q)!=int or not 1<=q<=9900000 or type(label)!=str or not 0<len(label)<=32 or label.strip()!=label:continue
        if any(c in '<>|\ufffd' or unicodedata.category(c) in ('Cc','Cs','Cf','Zp','Zl') for c in label):continue
        if label in pending:continue
        total=totals.get(label,0)+q*100
        if total>9223372036854775807:continue
        totals[label]=total
        pending.add(label)
    if not pending:return base
    rows=['SW2'+head[3:]]
    for label in sorted(totals,key=lambda k:(-totals[k],k))[:4096]:
        rows.append(('+' if label in pending else '')+str(totals[label])+'|'+label)
    return '\n'.join(rows)
def read(url):
    with urllib.request.urlopen(url,timeout=12) as res:
        data=res.read(1000001)
        if len(data)>1000000:raise ValueError()
        return data.decode('utf-8')
if __name__=='__main__':
    base=Path('board.txt').read_text(encoding='utf-8')
    cutoff=int(Path('audit.txt').read_text().strip())
    try:live=merge(base,cutoff,json.loads(read(URL)))
    except Exception:
        print('No matching report batch. Published totals remain authoritative.')
        live=base
    folder=Path('public')
    folder.mkdir(exist_ok=True)
    (folder/'board.txt').write_text(base,encoding='utf-8')
    (folder/'live.txt').write_text(live,encoding='utf-8')
    try:unchanged=read('https://scope404.github.io/stillwood-supporters/live.txt')==live
    except Exception:unchanged=False
    print('skip=1' if unchanged else 'skip=0')
