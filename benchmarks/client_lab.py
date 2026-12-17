from matrix import stage,base,lab
from run import run,root
import subprocess as sp,sys,os,time,json,math,shutil,threading,psutil
from pathlib import Path

def stats(us):
    ms=sorted(t/1000 for t in us)
    if len(ms)<100 or min(ms)<=0 or not 42000<=sum(ms)<=55000: raise ValueError('incomplete client trace')
    def slow(q):
        tail=ms[-math.ceil(len(ms)*q):]
        return 1000*len(tail)/sum(tail)
    return dict(frames=len(ms),fps=1000*len(ms)/sum(ms),low1=slow(.01),low01=slow(.001),
                p50=ms[math.ceil(.5*len(ms))-1],p95=ms[math.ceil(.95*len(ms))-1],p99=ms[math.ceil(.99*len(ms))-1],
                over50=sum(v>50 for v in ms),over250=sum(v>250 for v in ms))

def connect(p):
    def launch():
        import urllib.request
        for _ in range(90):
            if p.poll() is not None: return
            try:
                with urllib.request.urlopen('http://127.0.0.1:32148/info.json',timeout=1) as r:
                    if 'ocprobe' in json.load(r)['resources']: break
            except (OSError,ValueError,KeyError): pass
            time.sleep(1)
        else: return
        print('Ready: F8 > connect 127.0.0.1:32148',flush=True)
        if '--reconnect' in sys.argv or '--launch' in sys.argv and not any((x.info['name'] or '').lower().startswith('fivem') for x in psutil.process_iter(['name'])):
            sp.Popen([Path(os.environ['LOCALAPPDATA'])/'FiveM/FiveM.exe','fivem://connect/127.0.0.1:32148'])
    threading.Thread(target=launch,daemon=True).start()

if __name__=='__main__':
    v=sys.argv[1]
    if v not in ('A','C','E','I'): raise ValueError(v)
    hashes=stage(v)
    data=lab/'sceneData'
    shutil.copytree(lab/'cfx-data/resources/[managers]/spawnmanager',data/'resources/spawnmanager',dirs_exist_ok=True)
    out=Path('reports')/('client-'+v+'-'+time.strftime('%Y%m%d-%H%M%S'))
    out.mkdir(parents=True)
    from client_metrics import Monitor
    monitor=Monitor()
    monitor.start()
    try:
        d=run(v,0,out,matrix=dict(base=base,data=data,monitor=True,probe='client',on_start=connect,
          extra='ensure spawnmanager',timeout=360,expected=0,marker=monitor.marker))
    finally:
        monitor.save(out)
    d.update(hashes=hashes,variant=v)
    (out/'trace.json').write_text(json.dumps(d))
    result={scene:stats([int(t) for name,chunk in d['frames'] if name==scene for t in chunk.split(',')]) for scene in ['still','city']}
    (out/'metrics.json').write_text(json.dumps(result,indent=2))
    print(result)
