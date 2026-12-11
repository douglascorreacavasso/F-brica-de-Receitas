"""8 verificadores de propriedades por ciclo; sem LLMs."""

import sys as _sys
from pathlib import Path as _Path
_base = _Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_base / 'src'))
(_base / 'resultados_locais').mkdir(exist_ok=True)
import json,random,time,sys,tempfile
from pathlib import Path
from receitas_v30 import sintetizar_refinado,descobrir,aceita,OPS
from fabrica import Catalogo,digest
from mrc import MotorReceitas,Acao,aplicar
NOMES=('refinamento','isolamento','ambiguidade','orcamento','demonstracoes','sub_receitas','planejamento','catalogo')
def rejeita(fn):
    try: fn()
    except ValueError: return
    raise AssertionError('Entrada inválida aceita')
def run(n=50000,seed=30000):
    start=time.perf_counter(); stats={k:{'ok':0,'falhas':0} for k in NOMES}; fails=[]
    with tempfile.TemporaryDirectory() as td:
        cat=Catalogo(Path(td)/'db.sqlite'); previous=None
        for i in range(n):
            rng=random.Random(seed+i); base=str(rng.randrange(10**12)); a=' aB'+base+' '; b=' Cd'+base+' '; c=' eF'+base+' '; op=['aparar','maiusculas','minusculas','inverter']
            def ref():
                d={'treino':[[a,a.strip().upper()]],'contraexemplos':[[b,b.strip().upper()]],'validacao':[[c,c.strip().upper()]],'operacoes':op,'sondas':[base+' x ']}; r=sintetizar_refinado(d); assert r['acerto_validacao']==1 and aplicar(r['passos'],c,OPS)==c.strip().upper() and r['contraexemplos']==1
            def iso():
                d={'treino':[[a,a]],'validacao':[[a,a]],'operacoes':op}; rejeita(lambda:sintetizar_refinado(d)); d['validacao']=[[b,b]]; d['contraexemplos']=[[a,b]]; rejeita(lambda:sintetizar_refinado(d))
            def amb():
                d={'treino':[[base,base]],'validacao':[[base+'0',base+'0']],'operacoes':['maiusculas','minusculas'],'max_passos':1,'sondas':[a]}; r=sintetizar_refinado(d); assert r['estado']=='ambiguo' and r['sondas_divergentes']; d['validacao']=[[b,b.upper()]]; r2=sintetizar_refinado(d); assert r2['passos']==r['passos'] and r2['estado']=='requer_refinamento'
            def budget():
                lim=rng.randrange(1,5); d={'treino':[[a,'impossivel']],'validacao':[[b,b]],'operacoes':op,'max_candidatos':lim}; r=sintetizar_refinado(d); assert r['candidatos_examinados']==lim and r['limite_atingido']; d['max_passos']=True; rejeita(lambda:sintetizar_refinado(d))
            seq=['inicio'+base,'observar','validar']; t1=seq+['fim']; t2=seq+['revisar','fim']; data={'demonstracoes':[{'id':'1','passos':t1},{'id':'2','passos':t2}]}; model=None
            def demo():
                nonlocal model
                model=descobrir(data); assert aceita(model,t1) and aceita(model,t2) and not aceita(model,seq) and not aceita(model,seq+['fim','fim']); assert sum(x['frequencia'] for x in model['grafo_sequencial'])==len(t1)+len(t2)-2; rejeita(lambda:descobrir({'demonstracoes':[data['demonstracoes'][0]]*2}))
            def subs():
                m=model or descobrir(data); assert any(x['passos']==['observar','validar'] and x['suporte_casos']==2 for x in m['sub_receitas']); assert m['evidencia_sha256']==digest(data); assert all(x['suporte_casos']<=m['casos'] for x in m['sub_receitas'])
            def plan():
                cost=rng.randrange(10); actions=[Acao('caro',frozenset({'a'}),frozenset({'c'}),custo=20),Acao('primeiro',frozenset({'a'}),frozenset({'b'}),custo=cost),Acao('segundo',frozenset({'b'}),frozenset({'c'}),custo=1)]; p=MotorReceitas().planejar(['a'],['c'],actions); assert p.custo_total==cost+1 and p.passos==('primeiro','segundo'); assert MotorReceitas().planejar(['a'],['c'],actions,max_expansoes=0) is None
            def persist():
                nonlocal previous
                m=model or descobrir(data); assert digest(m)==digest(json.loads(json.dumps(m,ensure_ascii=False)))
                if i%100==0:
                    ident=cat.salvar(m); assert cat.salvar(m)==ident and cat.listar()[0]['id']==ident; previous=ident
                assert previous is not None
            for name,fn in zip(NOMES,(ref,iso,amb,budget,demo,subs,plan,persist)):
                try: fn(); stats[name]['ok']+=1
                except Exception as e:
                    stats[name]['falhas']+=1
                    if len(fails)<100: fails.append({'ciclo':i,'semente':seed+i,'verificador':name,'erro':repr(e)})
    r={'ciclos':n,'verificacoes':n*len(NOMES),'semente_inicial':seed,'resultados':stats,'falhas_exemplo':fails,'roundtrips_sqlite':(n+99)//100,'segundos':round(time.perf_counter()-start,3),'metodo':'8 verificadores automatizados por ciclo; catálogo SQLite amostrado; sem agentes LLM ou reescrita automática'}
    p=Path(__file__).resolve().parent.parent/'resultados_locais'/'bancada_v30.json';p.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(r,ensure_ascii=False)); return int(any(v['falhas'] for v in stats.values()))
if __name__=='__main__': sys.exit(run(int(sys.argv[1]) if len(sys.argv)>1 else 50000,int(sys.argv[2]) if len(sys.argv)>2 else 30000))
