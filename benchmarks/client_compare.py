from pathlib import Path
import json,statistics as st,sys
from analyse import write
from client_lab import stats

def validate(telemetry,metrics,trace):
    markers=telemetry['markers']
    if [m[0] for m in markers]!=['spawn','still','city','upload']:
        raise ValueError('incomplete or repeated client session')
    if len({(w,h) for _,_,w,h in markers})!=1 or any(w<=0 or h<=0 for _,_,w,h in markers):
        raise ValueError('resolution changed')
    times=[m[1] for m in markers]
    if any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('invalid stage order')
    for phase in ('still','city'):
        values=[int(t) for name,chunk in trace['frames'] if name==phase for t in chunk.split(',')]
        if stats(values)!=metrics[phase]:
            raise ValueError('metrics disagree with trace')

def collect(folder):
    telemetry=json.loads((folder/'telemetry.json').read_text())
    metrics=json.loads((folder/'metrics.json').read_text())
    trace=json.loads((folder/'trace.json').read_text())
    validate(telemetry,metrics,trace)
    results=[]
    for phase in ('still','city'):
        marks=[x for x in telemetry['markers'] if x[0]==phase]
        if len(marks)!=1: raise ValueError('missing scene')
        _,start,w,h=marks[0]
        samples=[x for x in telemetry['samples'] if x['phase']==phase]
        row=dict(trial=folder.name,variant=trace['variant'],phase=phase,width=w,height=h,**metrics[phase])
        for k in ('cpu','rss','gpu','gpu_mib','temp'):
            vals=[x[k] for x in samples if k in x]
            row[k]=st.mean(vals) if vals else None
        row['to_spawn_s']=next(t for name,t,_,_ in telemetry['markers'] if name=='spawn')
        results.append(row)
    return results

if __name__=='__main__':
    rows=[row for folder in sys.argv[1:] for row in collect(Path(folder))]
    if len({(r['width'],r['height']) for r in rows})!=1: raise ValueError('resolution')
    if {r['variant'] for r in rows}!={'A','E'}: raise ValueError('missing comparison')
    write(Path('reports'),'client-results',rows)
    for r in rows: print(r['variant'],r['phase'],round(r['fps'],2),r['p95'],r['p99'])
