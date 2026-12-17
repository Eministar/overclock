from matrix import stage,base,lab
from run import run,root,digest
import subprocess as sp, os, time, secrets, shutil, json, sys, tempfile
from pathlib import Path
from contextlib import contextmanager

binpath=Path('C:/Program Files/MariaDB 13.0/bin')
port=33947

@contextmanager
def database():
    with tempfile.TemporaryDirectory(dir=lab,prefix='ocdb-') as tmp:
        password=secrets.token_hex(18)
        app=secrets.token_hex(18)
        opts=dict(stdout=sp.DEVNULL,stderr=sp.PIPE,creationflags=sp.CREATE_NO_WINDOW)
        setup=sp.run([binpath/'mariadb-install-db.exe','--datadir='+tmp,'--password='+password,'--port='+str(port)],**opts)
        if setup.returncode: raise RuntimeError('MariaDB init failed')
        db=sp.Popen([binpath/'mariadbd.exe','--no-defaults','--datadir='+tmp,'--bind-address=127.0.0.1','--port='+str(port),'--skip-log-bin','--innodb-buffer-pool-size=96M'],stdout=sp.DEVNULL,stderr=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW)
        def sql(query):
            return sp.run([binpath/'mariadb.exe','--no-defaults','-h127.0.0.1','-P'+str(port),'-uroot','--protocol=tcp','--default-character-set=utf8mb4'],env=dict(os.environ,MYSQL_PWD=password),input=query,timeout=30,**opts)
        try:
            for i in range(60):
                if db.poll()!=None: raise RuntimeError('local database exited')
                if not sql(b'SELECT 1;').returncode: break
                time.sleep(.25)
            else: raise RuntimeError('DB not ready')
            seed=(lab/'esx/[SQL]/legacy.sql').read_bytes()
            query=b'CREATE DATABASE oc CHARACTER SET utf8mb4; USE oc;\n'+seed+f"""
CREATE TABLE oc_stock(id INT PRIMARY KEY,qty INT NOT NULL);
INSERT INTO oc_stock SELECT seq,100 FROM seq_1_to_128;
CREATE USER 'oc'@'127.0.0.1' IDENTIFIED BY '{app}';
GRANT ALL ON oc.* TO 'oc'@'127.0.0.1';
""".encode()
            result=sql(query)
            if result.returncode: raise RuntimeError('schema import failed')
            yield f'mysql://oc:{app}@127.0.0.1:{port}/oc?charset=utf8mb4'
        finally:
            if db.poll() is None:
                try:
                    sql(b'SHUTDOWN;')
                    db.wait(timeout=10)
                finally:
                    if db.poll() is None: db.kill();db.wait()

def resources():
    dst=lab/'rpData/resources'
    sources={'require':lab/'oxdeps/cfxlua-require','ox_lib':lab/'oxdeps/ox_lib','oxmysql':lab/'oxdeps/oxmysql','esx_lib':lab/'esx/[core]/esx_lib','es_extended':lab/'esx/[core]/es_extended'}
    for name,p in sources.items():
        shutil.copytree(p,dst/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git','.github'))
    for name,size in [('small',1),('medium',12),('large',64)]:
        path=dst/('oc_'+name)
        path.mkdir(exist_ok=True)
        (path/'fxmanifest.lua').write_text("fx_version 'cerulean'\ngame 'gta5'\nserver_only 'yes'\ndependency 'esx_lib'\nserver_script 'unit*.lua'\n")
        for i in range(size):
            (path/f'unit{i}.lua').write_text(f"local id={i}\nAddEventHandler('local:{name}:'..id,function() return id end)\n"*8)

def rp(v,steps,out):
    hashes=stage(v)
    resources()
    with database() as url:
        config=f'set mysql_connection_string "{url}"\nset oc_steps {steps}\nensure require\nensure ox_lib\nensure oxmysql\nensure esx_lib\nensure es_extended'
        data=run(v,0,out,matrix=dict(base=base,data=lab/'rpData',monitor=True,probe='roleplay',timeout=90+steps*.2,expected=30+steps//5,extra=config))
        if len(data['load'])!=steps: raise ValueError('incomplete')
        data.update(variant=v,hashes=hashes,probe=digest(Path('benchmarks/scenarios/roleplay/bench.lua')),steps=steps)
        (out/f'{v}.json').write_text(json.dumps(data))
        print(v,data['duration'],flush=True)

if __name__=='__main__':
    out=Path('reports')/('rp-'+time.strftime('%Y%m%d-%H%M%S'))
    out.mkdir(parents=True)
    for i,v in enumerate(sys.argv[1]):
        if i: time.sleep(65)
        rp(v,int(sys.argv[2]),out)
