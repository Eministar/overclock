import json,unittest,statistics,re
from pathlib import Path

class Release(unittest.TestCase):
    def test_evidence(self):
        folder=Path('website/public/data')
        rows=json.loads((folder/'results.json').read_text('utf8'))
        self.assertEqual(len(rows),46)
        for row in rows:
            src=folder/row['source']
            self.assertTrue(src.is_file())
            if Path('reports').exists():
                self.assertEqual(src.read_bytes(),(Path('reports')/row['source']).read_bytes())
            pairs=row['pairs']
            for i,k in enumerate(['reference','candidate']):
                self.assertAlmostEqual(row[k],statistics.mean(p[i] for p in pairs))
            if row['reference']:
                self.assertAlmostEqual(row['change'],statistics.mean(100*(b-a)/a for a,b in pairs))
            else: self.assertIsNone(row['change'])
        self.assertEqual(round(rows[2]['change'],2),-20.54)
        self.assertEqual(round(rows[34]['change'],1),14.8)

    def test_links(self):
        for p in [*Path('.').glob('*.md'),*Path('docs').glob('*.md')]:
            for link in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
                if not link.startswith(('http','#')):
                    self.assertTrue((p.parent/link.split('#')[0]).exists(),str(p)+' '+link)
