from pathlib import Path
import statistics as st
from analyse import write,percentile
import sys,json

def summary(folder):
    process=[]; latency=[]
    for f in sorted(folder.glob('?.json')):
        d=json.loads(f.read_text())
        s=d['samples']
        if len(d['load'])!=d['steps'] or len(s)<4: raise ValueError(f)
        busy=sum((b['t']-a['t'])*b['cpu']/100 for a,b in zip(s,s[1:]))
        threads={}
        for x in s:
            for tid,seconds in x['threads'].items():
                threads[tid]=max(threads.get(tid,0),seconds)
        process.append(dict(variant=d['variant'],steps=d['steps'],seconds=d['duration'],sampled_cpu_s=busy,
            cycles=d['cycles'],peak_thread_s=max(threads.values()),peak_rss_mib=max(x['rss'] for x in s)/2**20,
            hitches=len(d['hitches']),hitch_max_ms=max(map(int,d['hitches']),default=0)))
        series={}
        for key,n,t,m in d['rows']: series.setdefault(key,[]).append(int(t))
        for units,interval,work in d['load'][20:]:
            series.setdefault('interval',[]).append(interval)
            series.setdefault('burst' if units==24 else 'regular',[]).append(work)
        for name,values in series.items():
            latency.append(dict(variant=d['variant'],metric=name,n=len(values),mean=st.mean(values),p50=st.median(values),p95=percentile(values,.95),p99=percentile(values,.99)))
    write(folder,'process',process)
    write(folder,'latency',latency)
    for p in process: print(p)
    for r in latency:
        if r['metric'] in ['interval','regular','burst','db']: print(r)
if __name__=='__main__': summary(Path(sys.argv[1]))
