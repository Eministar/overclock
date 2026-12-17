"""Publish only the selected measurement fields. Run from repository root."""
from pathlib import Path
import csv,json,statistics,re
from analyse import interval

out=Path('website/public/data')
data=[]
def read(path):
    with (Path('reports')/path).open() as f:
        return list(csv.DictReader(f))

def add(group,title,unit,values,labels,method,n,status,limit,source,high=False):
    a,b=zip(*values)
    deltas=[100*(y/x-1) for x,y in values if x]
    data.append(dict(group=group,title=title,unit=unit,reference=statistics.mean(a),
        candidate=statistics.mean(b),pairs=values,labels=labels,method=method,sample=n,
        status=status,limit=limit,source=source,higher=high,change=statistics.mean(deltas) if deltas else None,
        ci=interval(deltas),version='0.2.0-dev',fxserver='38435',date='2026-12-17',
        hardware='Ryzen 5 7600 / 31.1 GiB / RTX 3060',os='Windows 11 x64'))

def export():
    data.clear()
    src='matrix-20261217-100724/summary.csv'
    rows={r['variant']:float(r['median_ms']) for r in read(src) if r['scenario']=='dispatch' and r['block']=='1'}
    for v,title in [('C','Lua scheduler'),('D','Native dispatch')]:
        add('Events',title,'ms',[(rows['B'],rows[v])],['Reference B','Variant '+v],
            'Median per 10,000 local events','1 pair · 10 rounds','Preliminary','First block excluded due to concurrent builds.',src)
    src='matrix-20261217-131335/summary.csv'
    rows=read(src)
    for k in ['numeric','single','missing','timer','float','signed','string','bool']:
        t={(int(r['block']),r['variant']):float(r['median_ms']) for r in rows if r['scenario']==k}
        vals=[(t[i,'G'],t[i,'H']) for i in range(4)]
        add('Native calls',{'numeric':'Integer · 00000123','single':'Integer · 0'}.get(k,k.title()),'ms',vals,
            ['Reference G','Parser H'],'Mean of block medians per 130,000 calls','4 pairs · 18 rounds each',
            'Repeated' if k in ('numeric','single') else 'Inconclusive','Relative change and 95% t interval use paired percentages. Exploratory, eight endpoints.',src)
    for folder,count in [('rp-20261217-125354',3600),('rp-20261217-102422',1200)]:
        group=f'ESX · {count}'
        def rp(title,unit,values,n,src):
            add(group,title,unit,[tuple(values)],['Stock A','Package E'],'ESX + MariaDB · 128 simulated records',str(n)+' per run · 1 pair','Preliminary','Local events only. Background load varied. No real multiplayer traffic.',src)
        src=folder+'/process.csv'
        rows={r['variant']:r for r in read(src)}
        for key,title,u,scale in [('sampled_cpu_s','CPU time','s',1),('cycles','CPU cycles','billion',1e9),('peak_thread_s','Busiest thread','s',1),('peak_rss_mib','Peak working set','MiB',1),('hitches','Hitch warnings','count',1)]:
            rp(title,u,[float(rows[v][key])/scale for v in 'AE'],count,src)
        src=folder+'/latency.csv'
        rows={(r['variant'],r['metric']):r for r in read(src)}
        for k,m,title in [('regular','mean','Regular work'),('burst','p99','Peak workload P99'),('db','p99','Database P99'),('interval','p95','Wait(0) interval P95'),('restart_small','p50','Restart · 1 script'),('restart_medium','p50','Restart · 12 scripts'),('restart_large','p50','Restart · 64 scripts')]:
            rp(title,'ms',[float(rows[v,k][m]) for v in 'AE'],rows['A',k]['n'],src)
    src='client-results.csv'
    for phase in ('still','city'):
        rows={r['variant']:r for r in read(src) if r['phase']==phase}
        for key,title in [('fps','Average FPS'),('low1','1% low'),('low01','0.1% low'),('p50','Frametime P50'),('p95','Frametime P95'),('p99','Frametime P99')]:
            high=not key.startswith('p')
            add('Client · '+phase,title,'FPS' if high else 'ms',[tuple(float(rows[v][key]) for v in 'AE')],
                ['Stock A','Package E'],'1920 × 1080 · GetFrameTime · 45 s',' / '.join(rows[v]['frames'] for v in 'AE')+' frames · 1 pair',
                'Observed','Build switch, client crash before E and restart. No causal FPS claim.',src,high)
    out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf8')
    for src in {r['source'] for r in data}:
        dest=out/src
        dest.parent.mkdir(parents=True,exist_ok=True)
        raw=(Path('reports')/src).read_bytes()
        if any(s in raw.lower() for s in [b'cfxk_',b'password',b'token',b'users\\',b'mysql://']): raise ValueError(src)
        if not re.fullmatch(rb'[A-Za-z0-9_,. \r\n+\-]+',raw): raise ValueError('Unexpected CSV content')
        dest.write_bytes(raw)

def graphic():
    pairs=data[2]['pairs']
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 510 394"><rect width="510" height="394" rx="14" fill="#10181b"/><g font-family="monospace" font-size="13" fill="#acbec3"><text x="34" y="34">GetConvarInt / median ms</text>']
    for n in range(0,81,20):
        y=320-n*3
        svg.append(f'<path d="M56 {y}H480" stroke="#28393b"/><text x="20" y="{y+4}">{n}</text>')
    for i,(a,b) in enumerate(pairs):
        x=105+i*108
        svg.append(f'<text x="{x-9}" y="347">0{i+1}</text>')
        for z,v,c in [(-20,a,'#8599a1'),(19,b,'#00d9c5')]:
            if v>80: raise ValueError('Rescale plot')
            svg.append(f'<rect x="{x+z-16}" y="{320-v*3}" width="32" height="{v*3}" fill="{c}"/><text x="{x+z}" text-anchor="middle" y="{310-v*3}" fill="#f3ffff">{v:g}</text>')
    svg.append('<text x="102" y="379">■ Reference G</text><text x="290" y="379" fill="#00d9c5">■ Parser H</text></g></svg>')
    (out.parent/'signal.svg').write_text(''.join(svg),encoding='utf8')

if __name__=='__main__':
    export()
    graphic()
