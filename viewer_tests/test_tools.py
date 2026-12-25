"""Checks for pack.py, gate.py and edit_test.py. Makes tiny test videos, uses no real film."""
import contextlib, io, json, subprocess, tempfile, unittest
from pathlib import Path
import edit_test, gate, pack, solo
from followup import table

def clip(path, colour, seconds=30):
    subprocess.run([pack.FF,'-v','error','-f','lavfi','-i',f'color={colour}:s=270x480:r=24:d={seconds}','-f','lavfi','-i',f'sine=frequency=300:duration={seconds}','-shortest',str(path)],check=True)
def quiet(f,*a):
    with contextlib.redirect_stdout(io.StringIO()) as o: f(*a)
    return o.getvalue()

class Gate(unittest.TestCase):
    def panel(self,hits,plain,control=(0,)):
        films={};rows=[]
        for g,rates in (('reference',hits),('ordinary',plain),('control',control)):
            for i,r in enumerate(rates):
                films[f'{g}{i}']=dict(group=g); rows+=[dict(film=f'{g}{i}',onemore=int(j<r)) for j in range(6)]
        return gate.check(rows,films)
    def test_gate(self):
        self.assertEqual(self.panel([5,4,6,5],[1,2,0,1])['status'],'passed on these titles only')
        self.assertEqual(self.panel([5,0,1,5],[5,2,0,4])['status'],'failed')
        self.assertEqual(self.panel([6]*6,[])['status'],'not calibrated')
        self.assertEqual(self.panel([3]*4,[3]*4)['status'],'failed')
        self.assertIn('quiet',self.panel([5,4,6,5],[1,2,0,1],(6,))['why'])
        self.assertFalse(self.panel([6]*6,[0]*6)['ranking_allowed'])

class Edit(unittest.TestCase):
    def test_numbers(self):
        self.assertAlmostEqual(edit_test.fisher(3,12,10,12),0.0121,places=3)
        self.assertEqual(edit_test.fisher(5,10,5,10),1)
        d,lo,hi=edit_test.gap(3,12,10,12); self.assertTrue(lo<d<hi and lo>0)
        self.assertEqual(edit_test.verdict(10,12,3,12,['a','b'])['reading'],'a is better')
        self.assertEqual(edit_test.verdict(5,12,6,12,['a','b'])['reading'],'no clear difference')
    def test_whole_path(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t); clip(t/'a.mp4','red'); clip(t/'b.mp4','blue')
            film=dict(group='selected',pair='p',probe='Which colour?',key='blue')
            spec=dict(primary='probe',films=[dict(film,name='one',cut='old',path='a.mp4'),dict(film,name='two',cut='new',path='b.mp4')])
            for bad in (dict(spec,primary='x'),dict(spec,films=spec['films'][:1]),dict(spec,films=[spec['films'][0],dict(spec['films'][1],key='red')])):
                with self.assertRaises(ValueError): pack.check(bad)
            (t/'list.json').write_text(json.dumps(spec))
            asr,pack.ASR=pack.ASR,t/'none'
            try: quiet(pack.build,t/'list.json',t/'cuts')
            finally: pack.ASR=asr
            quiet(solo.prepare,t/'run',t/'cuts/cache',9,'ending',12)
            c=solo.read(t/'run/solo.json'); self.assertEqual(c['primary'],'probe')
            for seat,v in c['seats'].items():
                new=c['films'][v['film']]['cut']=='new'; n=len(c['films'][v['film']]['segments'])
                answers=['k']*(n-2)+['end','image','detail','e' if new else 'n','s 8','blue' if new else 'red','a|b|c|d|e|f|g|h','2|1|none|none|none']
                (t/'run/answers'/f'{seat}.json').write_text(json.dumps(answers))
            quiet(solo.report,t/'run'); quiet(edit_test.sheet,t/'run')
            rows=edit_test.load(t/'run/coding.csv'); self.assertEqual(set(rows[0]),{'id','question','right_answer','answer','code'})
            for name in 'AB': table(t/f'{name}.csv',[dict(r,code=int(r['answer']=='blue')) for r in rows])
            said=quiet(edit_test.score,t/'run',t/'A.csv',t/'B.csv')
            self.assertIn('new is better',said); self.assertIn('registered outcome',said)
            self.assertIn('EXPLORATORY',quiet(edit_test.compare,t/'run','onemore'))
            table(t/'C.csv',[dict(r,code='') for r in rows])
            with self.assertRaises(SystemExit): quiet(edit_test.score,t/'run',t/'A.csv',t/'C.csv')
if __name__=='__main__': unittest.main()
