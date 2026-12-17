import time,threading,subprocess as sp,psutil,shutil,re,json
from pathlib import Path

class Monitor:
    def __init__(self):
        self.stamp=time.monotonic()
        self.samples=[]
        self.markers=[]
        self.phase='connecting'
        self.stop=threading.Event()
    def marker(self,line):
        match=re.search(rb'OCSTAGE (spawn|still|city|upload) (\d+) (\d+)',line)
        if match:
            name,w,h=match.groups()
            self.phase=name.decode()
            print(self.phase,int(w),int(h),flush=True)
            self.markers.append([self.phase,time.monotonic()-self.stamp,int(w),int(h)])
    def collect(self):
        target=None
        while not self.stop.wait(2):
            try:
                if not target or not target.is_running():
                    target=next((x for x in psutil.process_iter(['name']) if (x.info['name'] or '').lower().endswith('gtaprocess.exe')),None)
                    if target: target.cpu_percent()
                    continue
                row=dict(phase=self.phase,t=time.monotonic()-self.stamp,cpu=target.cpu_percent(),rss=target.memory_info().rss)
                if shutil.which('nvidia-smi.exe'):
                    res=sp.run(['nvidia-smi.exe','--query-gpu=utilization.gpu,memory.used,temperature.gpu','--format=csv,noheader,nounits'],capture_output=True,timeout=3,creationflags=sp.CREATE_NO_WINDOW)
                    if not res.returncode:
                        row['gpu'],row['gpu_mib'],row['temp']=map(float,res.stdout.splitlines()[0].split(b','))
                self.samples.append(row)
            except (OSError,ValueError,psutil.Error,sp.TimeoutExpired,IndexError): continue
    def start(self):
        self.thread=threading.Thread(target=self.collect,daemon=True)
        self.thread.start()
    def save(self,out):
        self.stop.set()
        self.thread.join(5)
        (out/'telemetry.json').write_text(json.dumps(dict(samples=self.samples,markers=self.markers)))
