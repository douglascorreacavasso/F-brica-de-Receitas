"""Bancada determinística de cinco verificadores por ciclo; não são instâncias LLM."""

import sys as _sys
from pathlib import Path as _Path
_base = _Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_base / 'src'))
(_base / 'resultados_locais').mkdir(exist_ok=True)
import json,random,time,tempfile,sys
from pathlib import Path
from mrc import MotorReceitas,Acao,aplicar
from estresse_governanca import caso_receita,caso_regra
from fabrica import sintetizar,planejar,Catalogo

def run(n=10000):
    counts={k:{'ok':0,'falhas':0} for k in ('planejamento','governanca','isolamento','orcamento','catalogo')}; fails=[]; start=time.perf_counter()
    with tempfile.TemporaryDirectory() as td:
        cat=Catalogo(Path(td)/'catalogo.sqlite3')
        for i in range(n):
            rng=random.Random(i+713); w=[f'{i}-{j}-{rng.randrange(100000)}' for j in range(8)]; ex=[[s,s[::-1]] for s in w];
            def isolamento():
                assert MotorReceitas(semente=i).sintetizar([('x','X')]*20) is None
                h=MotorReceitas(semente=i).sintetizar(ex+ex[:3]); assert h.entradas_treino+h.entradas_holdout==8 and h.entradas_holdout>=1
                assert aplicar(h.passos,'Teste_123')=='321_etseT'
            def orcamento():
                h=MotorReceitas(semente=i).sintetizar(ex,max_estados=1); assert h.estados_explorados==1 and h.limite_atingido
                try: MotorReceitas().sintetizar(ex,frac_holdout=1)
                except ValueError: pass
                else: raise AssertionError('fração inválida aceita')
            def persistencia():
                d={'inicio':['a'],'objetivo':['b'],'acoes':[{'nome':'mover','requer':['a'],'acrescenta':['b'],'custo':i%9}]}; r=planejar(d); a=cat.salvar(r); assert a==cat.salvar(r)
                assert r['passos']==['mover'] and r['estado_publicacao']=='candidato'
            def verificar(x):
                assert x['ok'],str(x)
            for k,fn in [('planejamento',lambda:verificar(caso_receita(i))),('governanca',lambda:verificar(caso_regra(i))),('isolamento',isolamento),('orcamento',orcamento),('catalogo',persistencia)]:
                try: fn(); counts[k]['ok']+=1
                except Exception as e:
                    counts[k]['falhas']+=1
                    if len(fails)<100: fails.append({'ciclo':i,'verificador':k,'erro':repr(e)})
    result={'ciclos_executados':n,'verificacoes':n*len(counts),'verificadores':counts,'falhas_exemplo':fails,'segundos':round(time.perf_counter()-start,3),'metodo':'verificadores automatizados; não são agentes IA independentes; não é prova de ausência de bugs'}
    p=Path(__file__).resolve().parent.parent/'resultados_locais'/'bancada_v29.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(result,ensure_ascii=False)); return int(any(v['falhas'] for v in counts.values()))
if __name__=='__main__': sys.exit(run(int(sys.argv[1]) if len(sys.argv)>1 else 10000))
