"""Pure API/CLI regressions: no GUI, database, model activation or action execution."""
import copy,hashlib,json,pathlib,subprocess,sys,unittest
from unittest.mock import patch
from desktop_core import processar,MODOS,AULAS,cenario,verificar
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'experiments'/'aprendiz'))
from benchmark import fixture,check_witness
class Tests(unittest.TestCase):
    def test_default_12_modes(self):
        self.assertEqual(len(MODOS),12);self.assertEqual(len(AULAS),12)
        for m in MODOS:
            with self.subTest(m=m):
                d,_=cenario(m);self.assertTrue(verificar(m,d,processar(m,d)))
    def test_closed_world_and_optin(self):
        d,*_=fixture('dev_chain',1)
        r=processar('aprendiz_observado',d)
        self.assertIsNotNone(r['passos']);self.assertFalse(r['executado']);self.assertFalse(r['promovido']);self.assertTrue(check_witness(d,r))
        self.assertEqual(r,processar('aprendiz_observado',d))
        for invalid in (dict(d,origem='real'),dict(d,path='file'),dict(d,atual={'ready':True}),dict(d,atual={**d['atual'],'tag':None}),dict(d,objetivo=[[]])):
            with self.assertRaises(ValueError):processar('aprendiz_observado',invalid)
        with self.assertRaises(ValueError):processar('aprendiz_observado',d,salvar=True)
    def test_negative_guard_and_witness_trace(self):
        d,*_=fixture('dev_interlock',2);r=processar('aprendiz_observado',d)
        self.assertEqual(r['aprendiz_bruto']['passos'],['b_complete'])
        self.assertEqual(r['passos'],['a_open','b_complete']);self.assertEqual(r['origem_plano'],'revisao_grafo_observado')
        self.assertTrue(check_witness(d,r))
    def test_no_unseen_transition(self):
        d,*_=fixture('dev_chain',0)
        before=d['atual']
        for k in ['treino','validacao']:
            d[k]=[x for x in d[k] if not (x['acao']=='a_stage' and x['antes']==before)]
        r=processar('aprendiz_observado',d);self.assertIsNone(r['passos']);self.assertEqual(r['estado'],'abstencao')
    def test_ambiguous_and_partition_rejection(self):
        d,*_=fixture('dev_chain',0)
        a=next(x for x in d['treino'] if x['sucesso'])
        v=copy.deepcopy(d);v['treino'].append({**a,'id':'conflict','sucesso':False,'depois':None})
        r=processar('aprendiz_observado',v);self.assertEqual(r['motivo'],'transicoes_ambiguas');self.assertIsNone(r['passos'])
        v=copy.deepcopy(d);v['validacao'].append({**a,'id':'leak'})
        with self.assertRaises(ValueError):processar('aprendiz_observado',v)
    def test_no_catalog_and_cli(self):
        d,*_=fixture('dev_chain',3)
        with patch('desktop_core.catalogo',side_effect=AssertionError('catalogo proibido')),patch('sqlite3.connect',side_effect=AssertionError('db proibido')):
            r=processar('aprendiz_observado',d)
        proc=subprocess.run([sys.executable,'-B',str(ROOT/'src'/'aprendiz_review.py')],input=json.dumps(d),capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(proc.stdout),r)
        fail=subprocess.run([sys.executable,'-B',str(ROOT/'src'/'aprendiz_review.py')],input=json.dumps(dict(d,origem='real')),capture_output=True,text=True)
        self.assertNotEqual(fail.returncode,0)
    def test_source_integrity_and_frozen_receipt(self):
        p=ROOT/'experiments'/'aprendiz';m=json.loads((p/'source-manifest.json').read_text())
        for f,entry in m.items():self.assertEqual(hashlib.sha256((ROOT/'src'/'motriz_aprendiz'/f).read_bytes()).hexdigest(),entry['repacked_sha256'])
        dev=json.loads((p/'dev-result.json').read_text());hold=json.loads((p/'holdout-result.json').read_text())
        sha=hashlib.sha256((p/'protocol.json').read_bytes()).hexdigest();self.assertEqual(dev['protocol_sha256'],sha);self.assertEqual(hold['protocol_sha256'],sha)
        self.assertEqual(len(hold['rows']),28);self.assertFalse(hold['promoted'])
        self.assertTrue(all(hold['gate'].values()))
if __name__=='__main__':unittest.main(verbosity=2)
