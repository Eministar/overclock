"""Regenerate local comparisons from completed rounds only."""
import html, json, statistics, math
from pathlib import Path
from run import report

def pctl(values,q):
    return sorted(values)[math.ceil(len(values)*q)-1]

def summarize(folder):
    raw=[json.loads(f.read_text()) for f in sorted(folder.glob('*-?.json'))]
    if {d['variant'] for d in raw}!={'A','B'}: return
    rows=[[d['variant'],d['number'],i//4,k,int(n),int(ms),float(mem)] for d in raw for i,(k,n,ms,mem) in enumerate(d['rows'])]
    report(rows,folder)
    if not all(d.get('load') for d in raw): return
    extra='<h2>Simulierte Eventlast</h2><p>32 lokale Events je Einheit pro Durchlauf. 40 Stichproben je Stufe und Prozess. Angaben in ms. Intervall zwischen Skriptfortsetzungen inklusive Wartezeit.</p>'
    result=[]
    for j,key in [(2,'Arbeitszeit'),(1,'Intervall')]:
        extra+=f'<h3>{key}</h3><table><tr><th>Events<th>A P50<th>B P50<th>A P95<th>B P95<th>A P99<th>B P99'
        for n in (0,32,64,128,256):
            row=dict(metric=key,events=n*32)
            extra+=f'<tr><td>{n*32}'
            for q in [.50,.95,.99]:
                for v in 'AB':
                    values=[r[j] for d in raw if d['variant']==v for r in d['load'] if r[0]==n]
                    value=pctl(values,q)
                    row[v+str(round(q*100))]=value
                    extra+=f'<td>{value}<b style="width:{value}px"></b>'
            result.append(row)
        extra+='</table>'
    (folder/'percentiles.json').write_text(json.dumps(result,indent=2))
    index=folder/'index.html'
    content=index.read_text(encoding='utf8')
    index.write_text(content.replace('<pre>',extra+'<h3>Konfiguration</h3><pre>'),encoding='utf8')
    print(folder,result[4],result[-1])

if __name__=='__main__':
    for folder in sorted(Path('reports').glob('20*')):
        summarize(folder)
