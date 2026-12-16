"""Build a single offline report. No audio, network requests or device access."""
from pathlib import Path
from score import get
import json,csv
rows=list(csv.DictReader(open('paired.csv',encoding='utf8')))
narrow=list(csv.DictReader(open('narrow.csv',encoding='utf8')))
assert len(rows)==len(narrow)==262
for r,b in zip(rows,narrow):
    assert (r['split'],r['i'],r['condition'])==(b['split'],b['i'],b['condition'])
    r['narrow']=b['narrow']
    r['nerr']=b['after']
    if r['split']=='commands': r['i']=r['i'].split('/')[-1]
    del r['audio']
short=list(csv.DictReader(open('short_results.csv',encoding='utf8')))
delta=0
for split in ['dev','holdout']:
    index={r['audio']:r for r in get(split)}
    for r in get(split+'_pr4'):
        delta+=int(r['hyp']!=index[r['audio']]['hyp'])
def safe(x):return json.dumps(x).replace('<',r'\u003c')
page=Path('view.html').read_text(encoding='utf8').replace('__ROWS__',safe(rows)).replace('__SHORT__',safe(short)).replace('__DELTA__',str(delta))
Path('PadChat-results.html').write_text(page,encoding='utf8')
