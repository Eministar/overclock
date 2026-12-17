from pathlib import Path
import json, csv, time, subprocess, shutil, re, hashlib, os, statistics, platform, sys
import psutil, threading

root=Path(__file__).resolve().parents[1]
os.chdir(root)
config_path=root/'lab/config-path.txt'
cfg=Path(os.environ.get('OC_SERVER_CFG') or (config_path.read_text('utf8').strip() if config_path.exists() else 'lab/server.cfg'))
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(v,number,out,*,matrix=None):
    base=root/'lab'/v
    data=root/'lab'/('data'+v)
    if matrix:
        base=matrix['base']
        data=matrix.get('data',root/'lab'/'matrixData')
    data.mkdir(exist_ok=True)
    shutil.copytree(root/'benchmarks/scenarios'/(matrix['probe'] if matrix else 'probe'),data/'resources/ocprobe',dirs_exist_ok=True)
    match=re.search(r'(?im)^\s*sv_licenseKey\s+"?(cfxk_[A-Za-z0-9_-]+)',cfg.read_text(encoding='utf-8-sig'))
    if not match: raise ValueError('license unavailable')
    secret=match[1]
    config=data/'local.cfg'
    samples=[]
    monitor='--no-sampling' not in sys.argv
    if matrix: monitor=matrix['monitor']

    extra=matrix['extra'] if matrix else ''
    started=time.perf_counter()
    try:
        with config.open('x') as f:
            f.write(f'''endpoint_add_tcp "127.0.0.1:32148"
endpoint_add_udp "127.0.0.1:32148"
sv_master1 ""
sv_maxclients 4
sv_hostname "STAR Labs local"
sets sv_projectName "OC Lab"
sets sv_projectDesc "Local test"
sv_licenseKey "{secret}"

add_ace resource.ocprobe command.quit allow
{extra}
ensure ocprobe
''')
    except FileExistsError:
        raise RuntimeError('existing config, refusing overwrite')
    try:
        with subprocess.Popen([base/'FXServer.exe','+exec','local.cfg','+set','onesync','on'],stdin=subprocess.PIPE,cwd=data,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW) as p:
            try:
                proc=psutil.Process(p.pid) if monitor else None
                import ctypes
                cycles=ctypes.c_ulonglong()
                def read_cycles():
                    if ctypes.windll.kernel32.QueryProcessCycleTime(ctypes.c_void_p(int(p._handle)),ctypes.byref(cycles)):
                        return cycles.value
                buf=[]
                fatal=threading.Event()
                def drain():
                    for line in p.stdout:
                        buf.append(line)
                        if matrix and matrix.get('marker') and b'OCSTAGE ' in line:
                            matrix['marker'](line)
                        if matrix and b'SCRIPT ERROR' in line:
                            fatal.set()
                reader=threading.Thread(target=drain,daemon=True)
                reader.start()
                if matrix and matrix.get('on_start'): matrix['on_start'](p)
                while True:
                    try:
                        p.wait(timeout=.25)
                        break
                    except subprocess.TimeoutExpired:
                        if fatal.is_set() or time.perf_counter()-started>(matrix['timeout'] if matrix else 75):
                            p.kill()
                            p.wait()
                            break
                        if not monitor: continue
                        try:
                            samples.append(dict(t=time.perf_counter()-started,cycles=read_cycles(),rss=proc.memory_info().rss,cpu=proc.cpu_percent(),threads={t.id:t.user_time+t.system_time for t in proc.threads()}))
                        except psutil.Error: pass
            finally:
                if p.poll() is None: p.kill();p.wait()
                total_cycles=read_cycles()
    finally:
        config.unlink(missing_ok=True)
    reader.join(3)
    log=b''.join(buf)
    log=re.sub(r'\x1b\[[\d;]*m','',log.decode(errors='replace')).replace(secret,'[redacted]')
    rows=re.findall(r'OCROW (\w+) (\d+) (\d+) (-?[\d.]+)',log)
    load=[list(map(int,t)) for t in re.findall(r'OCLOAD (\d+) (\d+) (\d+)',log)]
    if matrix:
        if 'HTTP 429' in log: raise RuntimeError('HTTP 429')
        if 'SIGSEGV' in log or 'OCPASS' not in log or 'SCRIPT ERROR' in log or p.returncode not in (0,1) or len(rows)!=matrix['expected']:
            for line in log.splitlines():
                if re.search('SCRIPT ERROR|Couldn.t start|Could not find dependency|Failed to load|Error loading script|^.*?Error:',line) and not re.search('cfxk|mysql://|password|token',line,re.I): print(line[:200])
            raise RuntimeError(f"probe failure rc={p.returncode} rows={len(rows)}")
        frames=re.findall(r'OCFRAMES (still|city) ([0-9,]+)',log)
        return dict(frames=frames,cycles=total_cycles,rows=rows,load=load,samples=samples,duration=time.perf_counter()-started,
            hitches=re.findall(r'hitch warning: .*?(\d+) milliseconds',log),exit=p.returncode)
    if len(load)!=200 or 'SIGSEGV' in log or p.returncode not in (0,1) or 'OCPASS' not in log or len(rows)!=32 or 'SCRIPT ERROR' in log:
        print('HTTP 429' if '429' in log else 'Probe failed',p.returncode,'SIGSEGV' in log,'OCPASS' in log,'SCRIPT ERROR' in log)
        raise RuntimeError(f'{v}: invalid run ({len(rows)} rows)')
    stats=dict(load=load,exit_code=p.returncode,version=re.findall(r'FXServer-master[^\s]+',log)[:1],variant=v,number=number,samples=samples,hitches=re.findall(r'hitch warning: .*?(\d+) milliseconds',log),duration=time.perf_counter()-started,rows=rows)
    (out/f'{number}-{v}.json').write_text(json.dumps(stats))
    print(v,number,rows[4::4],flush=True)
    return [[v,number,i//4,k,int(n),int(ms),float(mem)] for i,(k,n,ms,mem) in enumerate(rows)]

def report(rows,out):
    with (out/'results.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['variant','process','round','scenario','iterations','ms','heap_delta_KiB'])
        w.writerows(rows)
    with (out/'load.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['variant','process','units','interval_ms','work_ms'])
        for file in sorted(out.glob('*-?.json')):
            d=json.loads(file.read_text())
            w.writerows([[d['variant'],d['number'],*r] for r in d.get('load',[])])
    html='<meta charset=utf-8><title>OVERCLOCK</title><style>body{background:#10151b;color:white;font:18px system-ui;margin:6%}td,th{padding:10px;text-align:right}b{display:block;background:#00d9c5;height:6px}em{color:salmon}</style><h1>STAR Labs / OVERCLOCK™ 0.1</h1><p>Lokale FXServer · keine Spieler · A / B · Module siehe Hashes · Median in ms · Runde 0 verworfen</p><table><tr><th>Test<th>A<th>B<th>Δ Zeit<th>P95 A / B'
    for k in sorted(set(r[3] for r in rows)):
        a,b=[sorted(r[5] for r in rows if r[0]==v and r[2] and r[3]==k) for v in 'AB']
        x,y=map(statistics.median,[a,b])
        d=f'{100*(y/x-1):+.2f}%' if x else '–'
        print(k,x,y,d)
        html+=f'<tr><td>{k}<td>{x}<b style="width:100px"></b><td>{y}<b style="width:{100*y/max(1,x)}px"></b><td>'+ (f'<em>{d}</em>' if y>x else d)+f'<td>{a[int(.95*len(a))]} / {b[int(.95*len(b))]}'
    (out/'index.html').write_text(html+'</table><p>Blockzeiten, keine Tickzeiten oder FPS. Positive Werte = langsamer. Keine Produktionslast.</p><pre>'+ (out/'meta.json').read_text()+'</pre>',encoding='utf8')

if __name__=='__main__':
    out=Path('reports')/time.strftime('%Y%m%d-%H%M%S')
    out.mkdir(parents=True)
    impl=Path('lab/A/citizen-server-impl.dll')
    if digest(impl)!=digest(Path('lab/B/citizen-server-impl.dll')): raise ValueError('server mismatch')
    build=re.search(rb'FXServer-master SERVER v([0-9.]+)',impl.read_bytes())
    meta=dict(sampling='--no-sampling' not in sys.argv,fxserver=build[1].decode() if build else 'unknown',crt=[digest(Path('lab')/v/'msvcp140.dll') for v in 'AB'],version='0.1.0',resource_core=[digest(Path('lab')/v/'citizen-resources-core.dll') for v in 'AB'],cpu=platform.processor(),os=platform.platform(),ram=psutil.virtual_memory().total,probe=digest(Path('benchmarks/scenarios/probe/bench.lua')),onesync=True)
    for name in ['FXServer.exe','citizen-scripting-lua.dll','citizen/scripting/lua/scheduler.lua']:
        hashes=[digest(Path('lab')/v/name) for v in 'AB']
        if not name.endswith('.lua') and hashes[0]!=hashes[1]: raise ValueError(name)
        meta[name]=hashes
    (out/'meta.json').write_text(json.dumps(meta,indent=2))
    rows=[]
    for i,v in enumerate(sys.argv[1] if len(sys.argv)>1 else 'BA'):
        if v not in 'AB': raise ValueError(v)
        if i: time.sleep(75)
        rows.extend(run(v,i,out))
        if len(set(r[0] for r in rows))==2: report(rows,out)
