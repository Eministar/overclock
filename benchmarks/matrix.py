from run import root,run,digest
from pathlib import Path
import time,shutil,json,platform,sys,psutil,argparse,os
from native_toggle import interface
lab=root/'lab'
base=lab/'matrixServer'
crt=['concrt140.dll','msvcp140.dll','vcruntime140.dll','vcruntime140_1.dll']
core='citizen-resources-core.dll'
scheduler='citizen/scripting/lua/scheduler.lua'

def stage(v):
    if v not in list('ABCDEFGHI'): raise ValueError(v)
    if any((p.info['name'] or '').lower().startswith('fxserver') for p in psutil.process_iter(['name'])): raise RuntimeError('server running')
    files={p.name:p for p in (lab/'A').iterdir() if p.suffix.lower() in ['.dll','.exe','.json']}
    files.update({p.relative_to(lab/'A').as_posix():p for p in (lab/'A/citizen').rglob('*') if p.is_file()})
    if v!='A':
        if digest(lab/'B/msvcp140.dll')!='0f885b509a685d2bbfa652fed26b5fb31d88fbdab0a978c641d1c7b8aa460aa9':
            raise RuntimeError('Run native/crt.ps1 -OnlyB before native tests')
        for name in crt: files[name]=lab/'B'/name
    if v in 'BCDEI':
        files[core]=lab/'native'/('A.dll' if v in 'BCI' else 'B.dll')
    if v in 'GH':
        key='citizen-scripting-core.dll'
        files[key]=lab/'native'/('ScriptBase.dll' if v=='G' else 'ScriptFast.dll')
        if interface(files[key])!=interface(lab/'A'/key): raise ValueError('scripting ABI')
    if v in 'CE':
        files[scheduler]=lab/'B'/scheduler
        if digest(files[scheduler])!='397b59ad8eeed9ea0408216e74cb9482867b793bc07501327add395f74a08793':
            raise RuntimeError('Unexpected scheduler in B')
    if v=='I': files[scheduler]=lab/'scoped.lua'
    if interface(files[core])!=interface(lab/'A'/core): raise ValueError('ABI')
    hashes={}
    for name,p in files.items():
        dest=base/name
        hashes[name]=digest(p)
        if not dest.exists() or digest(dest)!=hashes[name]:
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,dest)
            if digest(dest)!=hashes[name]: raise IOError(name)
    return hashes

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--orders',default='AFBCDE,EDCBFA')
    parser.add_argument('--rounds',type=int,default=12)
    parser.add_argument('--spacing',type=int,default=65)
    parser.add_argument('--monitor',choices=['on','off','cross'],default='on')
    args=parser.parse_args()
    if args.rounds<4 or args.spacing<0: raise ValueError(args)
    native=any(v in args.orders for v in 'GH')
    if native and not set(args.orders)<=set('GH,'): raise ValueError('mixed probes')
    probe='nativeprobe' if native else 'matrix'
    cases=['0','00000123','999999999','-7','+42',' 123','tRuE','FALSE','123xyz','bad','99999999999','2147483647']
    extra=f'set oc_rounds {args.rounds}'
    if native:
        extra+='\nset oc_float 1.5'+''.join(f'\nset oc_case{i} "{x}"' for i,x in enumerate(cases,1))
    out=Path('reports')/('matrix-'+time.strftime('%Y%m%d-%H%M%S'))
    out.mkdir(parents=True)
    print(out,flush=True)
    (out/'meta.json').write_text(json.dumps(dict(args=vars(args),version='0.3.0',build='38435',cpu=platform.processor(),ram=psutil.virtual_memory().total,os=platform.platform(),probe=digest(Path('benchmarks/scenarios')/probe/'bench.lua')),indent=2))
    start=0
    for block,order in enumerate(args.orders.split(',')):
        for i,v in enumerate(order):
            time.sleep(max(0,start+args.spacing-time.monotonic()))
            hashes=stage(v)
            mon=args.monitor=='on' or (args.monitor=='cross' and block%2==0)
            start=time.monotonic()
            print(time.strftime('%T'),block,v,mon,flush=True)
            data=run(v,i,out,matrix=dict(base=base,monitor=mon,probe=probe,timeout=60+args.rounds*3,expected=(8 if native else 14)*args.rounds,extra=extra))
            data.update(variant=v,block=block,position=i,monitor=mon,hashes=hashes)
            (out/f'{block}-{i}-{v}.json').write_text(json.dumps(data))
            print('PASS',data['duration'],flush=True)
if __name__=='__main__': main()
