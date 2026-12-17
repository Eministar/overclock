"""Offline estimates. Independent samples are starts, not individual Lua blocks."""
import csv, json, statistics as st, math, sys, itertools
from pathlib import Path
from collections import defaultdict

def percentile(values,q):
    return sorted(values)[math.ceil(len(values)*q)-1]

def interval(values):
    # Two-sided Student t critical values at 95%. Conservative lower df beyond table.
    if len(values)<2: return None
    t=[0,12.706,4.303,3.182,2.776,2.571,2.447,2.365,2.306,2.262,2.228]
    m=st.mean(values)
    radius=t[min(len(values)-1,10)]*st.stdev(values)/math.sqrt(len(values))
    return m-radius,m+radius

def classify(values):
    bounds=interval(values)
    if len(values)<3: return 'insufficient'
    if bounds[0]>0: return 'regression'
    if bounds[1]<0: return 'gain'
    return 'uncertain'

def write(folder,name,rows):
    if not rows: return
    with (folder/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def analyse(folder):
    meta=json.loads((folder/'meta.json').read_text())
    table=[]; process=[]; contrasts=[]
    group=defaultdict(dict)
    for path in sorted(folder.glob('*-*-?.json')):
        d=json.loads(path.read_text())
        v=d['variant']; b=d['block']
        dirty=folder.name=='matrix-20261217-100724' and b==0 and v in 'CDE'
        s=d['samples']
        process.append(dict(block=b,variant=v,monitor=d['monitor'],build_overlap=dirty,
          duration_s=d['duration'],max_rss_MiB=max((x['rss']/1048576 for x in s),default=None),
          sampled_cpu_s=sum(x['cpu']*(x['t']-prev['t'])/100 for prev,x in zip(s,s[1:])) if len(s)>1 else None,
          cycles=d.get('cycles'),hitches=len(d['hitches'])))
        metrics=defaultdict(list)
        for key,n,dt,heap in d['rows']: metrics[key].append(int(dt))
        for key,seq in metrics.items():
            if len(seq)!=meta['args']['rounds']: raise ValueError(path)
            a=seq[2:]
            table.append(dict(block=b,variant=v,monitor=d['monitor'],build_overlap=dirty,scenario=key,
                n=len(a),median_ms=st.median(a),mean_ms=st.mean(a),sd_ms=st.stdev(a),
                p95_ms=percentile(a,.95),p99_ms=percentile(a,.99)))
            if not dirty: group[key,b][v]=st.median(a)
    for pair in ['AF','FB','BC','BD','CE','DE','AE','GH','CI','BI']:
        for metric in sorted({k for k,b in group}):
            values=[100*(data[pair[1]]/data[pair[0]]-1) for (key,b),data in group.items()
                    if key==metric and all(v in data for v in pair) and data[pair[0]]]
            if not values: continue
            bounds=interval(values) or (None,None)
            contrasts.append(dict(pair=pair,metric=metric,starts=len(values),delta_pct=st.mean(values),
                            low95=bounds[0],high95=bounds[1],status=classify(values)))
    write(folder,'process',process)
    write(folder,'summary',table)
    write(folder,'effects',contrasts)
    for entry in contrasts:
        if entry['metric'] in ('native','dispatch','numeric','single','mixed','alternating','lua'):
            print(entry['pair'],entry['metric'],entry['starts'],round(entry['delta_pct'],2),entry['status'])
    return any(r['status']=='regression' for r in contrasts)

if __name__=='__main__':
    fail=[analyse(Path(folder)) for folder in sys.argv[1:] if folder!='--gate']
    if '--gate' in sys.argv and any(fail): sys.exit(2)
