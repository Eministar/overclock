from pathlib import Path
import hashlib, shutil, sys, os
import psutil, pefile

base=Path(__file__).resolve().parents[1]/'lab'
name='citizen-resources-core.dll'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def interface(p):
    pe=pefile.PE(str(p))
    try:
        return (pe.FILE_HEADER.Machine,{(s.ordinal,s.name) for s in pe.DIRECTORY_ENTRY_EXPORT.symbols},
                {i.dll.lower() for i in pe.DIRECTORY_ENTRY_IMPORT},
                {(i.dll.lower(),s.name,s.ordinal) for i in pe.DIRECTORY_ENTRY_IMPORT for s in i.imports if (base/'A'/i.dll.decode()).exists() and i.dll.lower().startswith(b'vfs')})
    finally: pe.close()

def select(mode):
    if any((p.info['name'] or '').lower().startswith('fxserver') for p in psutil.process_iter(['name'])):
        raise RuntimeError('stop lab first')
    for v in 'AB':
        current=base/v/name
        backup=base/'native'/(v+'.stock')
        if not backup.exists():
            if sha(current)!=sha(base/'A'/name): raise ValueError('unknown stock')
            shutil.copyfile(current,backup)
        candidate=base/'native'/(v+'.dll')
        source=candidate if mode=='pair' or (v=='B' and mode=='combined') else backup
        if sha(current) not in {sha(backup),sha(candidate)}: raise ValueError('unknown dll')
        if interface(backup)!=interface(source): raise ValueError('PE mismatch')
        tmp=current.with_suffix('.tmp')
        shutil.copyfile(source,tmp)
        if sha(tmp)!=sha(source): raise ValueError('copy')
        os.replace(tmp,current)
        print(v,sha(current))
if __name__=='__main__':
    mode=sys.argv[1]
    if mode not in ('pair','stock','combined'): raise ValueError(mode)
    select(mode)
