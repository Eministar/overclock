import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'))
import json,unittest,statistics
from analyse import classify,interval
from client_lab import stats
from client_compare import validate,collect

class Measurements(unittest.TestCase):
    def test_client_export(self):
        for path in Path('reports').glob('client-*/metrics.json'):
            self.assertEqual(len(collect(path.parent)),2)
        markers=[[phase,i,1920,1080] for i,phase in enumerate(('spawn','still','city','upload'))]
        telemetry={'markers':markers}
        frames=[10000]*4500
        trace={'frames':[(p,','.join(map(str,frames))) for p in ('still','city')]}
        metrics={p:stats(frames) for p in ('still','city')}
        validate(telemetry,metrics,trace)
        metrics['city']['fps']=200
        with self.assertRaisesRegex(ValueError,'metrics'): validate(telemetry,metrics,trace)
        markers[-1][-1]=720
        with self.assertRaisesRegex(ValueError,'resolution'): validate(telemetry,metrics,trace)
        markers.pop()
        with self.assertRaisesRegex(ValueError,'session'): validate(telemetry,metrics,trace)

    def test_decisions(self):
        self.assertEqual('insufficient',classify([1,1]))
        self.assertEqual('gain',classify([-10,-10,-11]))
        self.assertEqual('regression',classify([10,10,11]))
        self.assertEqual('uncertain',classify([-9,2,7]))
        self.assertIsNone(interval([3]))
    def test_frame_math(self):
        with self.assertRaises(ValueError): stats([])
        self.assertEqual(stats([10000]*4500)['fps'],100)
        frame=stats([10000]*4450+[500000])
        self.assertEqual(frame['over250'],1)
        self.assertLess(frame['low01'],frame['low1'])
    def test_matrix(self):
        for folder in Path('reports').glob('matrix-*'):
            inputs={}
            for p in folder.glob('*-*-?.json'):
                d=json.loads(p.read_text())
                v=d['variant']
                self.assertEqual(inputs.setdefault(v,d['hashes']),d['hashes'])
                self.assertNotIn('cfxk_',p.read_text())
                if not d['monitor']: self.assertFalse(d['samples'])
            for pair,expected in [('AF',{'msvcp140.dll','concrt140.dll','vcruntime140.dll','vcruntime140_1.dll'}),
                                  ('FB',{'citizen-resources-core.dll'}),('BD',{'citizen-resources-core.dll'}),
                                  ('BC',{'citizen/scripting/lua/scheduler.lua'}),('DE',{'citizen/scripting/lua/scheduler.lua'}),
                                  ('GH',{'citizen-scripting-core.dll'})]:
                a,b=pair
                if a in inputs and b in inputs:
                    self.assertEqual(inputs[a].keys(),inputs[b].keys())
                    self.assertEqual(expected,{k for k in inputs[a] if inputs[a][k]!=inputs[b][k]})

    def test_roleplay(self):
        for file in Path('reports').glob('rp-*/?.json'):
            d=json.loads(file.read_text())
            self.assertEqual(len(d['load']),d['steps'])
            self.assertEqual(sum(r[0]=='db' for r in d['rows']),d['steps']//5)
            self.assertEqual(sum(r[0]==24 for r in d['load']),d['steps']//20)
            self.assertGreater(d['cycles'],0)
            for size in ['small','medium','large']:
                for name in ['start_','restart_']:
                    self.assertEqual(sum(r[0]==name+size for r in d['rows']),5)

if __name__=='__main__': unittest.main()
