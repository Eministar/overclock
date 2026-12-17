import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'))
import tempfile, unittest, json, statistics, subprocess
from inspect_resources import scan
class Checks(unittest.TestCase):
    def test_scanner(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for ext in ('cs','js','lua'):
                (root/('test.'+ext)).write_text('Wait(0)')
            for f in ('a.ytd','b.ydr'): (root/f).write_bytes(b'test')
            (root/'protected').mkdir()
            (root/'protected/.fxap').touch()
            (root/'protected/example.lua').write_text('Wait(0)')
            result=scan(root)
            self.assertEqual(len(result['review']),3)
            self.assertEqual(len(result['assets']),1)
            self.assertEqual(len(result['skipped']),1)

    def test_samples(self):
        for p in Path('reports').glob('20*/*-?.json'):
            rows=json.loads(p.read_text())['rows']
            self.assertEqual(len(rows),32)
            for i,k in enumerate(['dispatch','native','codec','lua']):
                self.assertEqual([r[0] for r in rows[i::4]],[k]*8)

    def test_unknown_scheduler(self):
        exe=Path('target/release/overclock.exe').resolve()
        with tempfile.TemporaryDirectory() as d:
            for v in 'AB':
                p=Path(d)/'lab'/v/'citizen/scripting/lua/scheduler.lua'
                p.parent.mkdir(parents=True)
                p.write_bytes(b'unknown')
            self.assertNotEqual(subprocess.run([exe,'build'],cwd=d,capture_output=True).returncode,0)
            self.assertEqual(p.read_bytes(),b'unknown')
if __name__=='__main__': unittest.main()
