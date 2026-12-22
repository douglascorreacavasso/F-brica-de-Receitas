import copy,http.client,json,os,statistics,subprocess,sys,tempfile,unittest
from pathlib import Path
from receitas_aprendizado import aprender_prior
from receitas_v32 import replanejar

def scenario(n,style='parallel'):
    facts=['pronto','conferido','feito','erro']+[f'd{i}' for i in range(n)]
    actions=[{'nome':f'a_atualiza_{i}','requer':['pronto']+([f'd{i-1}'] if style=='chain' and i else []),
              'acrescenta':[f'd{i}']} for i in range(n)]
    actions+= [{'nome':'y_conferir','requer':['pronto'],'impede':['erro'],'acrescenta':['conferido']},
               {'nome':'z_registrar','requer':['conferido'],'acrescenta':['feito']}]
    return {'contexto':'oficina-teste','fatos':facts,'atual':{f:f=='pronto' for f in facts},
            'acoes':actions,'objetivo':{'feito':True},'max_expansoes':1000}

class TestAprendizado(unittest.TestCase):
    def test_delta_holdout_and_invariants(self):
        original=[scenario(n) for n in range(2,6)]
        model=aprender_prior({'contexto':'oficina-teste','treino':original})['modelo']
        self.assertEqual(model['pesos'],{'y_conferir':4,'z_registrar':4})
        cold=[];guided=[]
        for style in ('chain','parallel'):
            for n in range(6,12):
                d=scenario(n,style)
                a=replanejar(d);b=replanejar(dict(d,prior_navegacao=model))
                self.assertEqual((a['custo'],a['passos']),(b['custo'],b['passos']))
                cold.append(a['expansoes']);guided.append(b['expansoes'])
        self.assertLess(statistics.mean(guided),statistics.mean(cold))
        bad=scenario(15);bad['atual']['erro']=True
        self.assertEqual(replanejar(dict(bad,prior_navegacao=model,max_expansoes=4))['estado'],'busca_incompleta')
        blocked=scenario(10,'chain');blocked['bloqueadas']=['z_registrar']
        self.assertEqual(replanejar(dict(blocked,prior_navegacao=model))['estado'],'sem_plano_no_modelo')
        cheaper=scenario(12,'chain');cheaper['acoes'].append({'nome':'a_barato','requer':['pronto'],'acrescenta':['feito']})
        self.assertEqual(replanejar(dict(cheaper,prior_navegacao=model))['passos'],['a_barato'])
        same=copy.deepcopy(original[0]);same['acoes'].reverse()
        with self.assertRaisesRegex(ValueError,'repetido'):
            replanejar(dict(same,prior_navegacao=model))
        broken=copy.deepcopy(model);broken['pesos']['z_registrar']=200
        with self.assertRaisesRegex(ValueError,'Integridade'):
            replanejar(dict(cheaper,prior_navegacao=broken))
        print('RECEITAS_HOLDOUT',cold,guided,'total',sum(cold),sum(guided))

    def test_real_http_catalog(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(__file__).parents[1]/'src'
            with subprocess.Popen([sys.executable,'app.py','--sem-navegador'],cwd=src,
                                  env=dict(os.environ,FABRICA_DADOS=d),stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL,text=True) as p:
                try:
                    import re
                    port=int(re.search(r':(\d+)/',p.stdout.readline())[1])
                    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=5)
                    conn.request('GET','/')
                    page=conn.getresponse().read().decode()
                    token=re.search(r"token='([^']+)'",page)[1]
                    def post(route,data):
                        conn.request('POST','/api/'+route,json.dumps(data),
                                     {'X-Fabrica-Token':token,'Content-Type':'application/json'})
                        r=conn.getresponse();self.assertEqual(r.status,200);return json.loads(r.read())
                    model=post('aprender_prior',{'contexto':'oficina-teste','treino':[scenario(3),scenario(4)]})
                    self.assertIn('catalogo_id',model)
                    result=post('replanejar',dict(scenario(6),prior_navegacao=model['modelo']))
                    self.assertEqual(result['custo'],2)
                    conn.close()
                finally:p.terminate();p.wait(timeout=10)
