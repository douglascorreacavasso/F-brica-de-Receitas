"""100k seeded adversarial cycles; independent bounded reference oracles."""

import sys as _sys
from pathlib import Path as _Path
_base = _Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_base / 'src'))
(_base / 'resultados_locais').mkdir(exist_ok=True)
import random,json,time,sys
from pathlib import Path
from itertools import permutations
from receitas_v32 import *
from receitas_v31 import decompor,conformidade
from receitas_v30 import descobrir,aceita
NAMES=('parametros','ambiguidade','guardas','desconhecidos','grafo','ciclo','replanejamento','orcamento','regressao','identidade')
def reject(f):
    try:f()
    except ValueError:return
    raise AssertionError('entrada inválida aceita')
def run(n,seed):
    stats={k:{'ok':0,'falhas':0} for k in NAMES}; failures=[];start=time.perf_counter()
    for i in range(n):
        s=seed+i;r=random.Random(s); a,b,c=[f'{x}{r.randrange(100000)}' for x in 'abc'];
        def row(id,v,arg):return {'id':id,'vinculos':{'objeto':v},'passos':[{'acao':'mover','args':[arg,'fixo',arg]}]}
        p={'papeis':['objeto'],'treino':[row('t1',a,a),row('t2',b,b)],'validacao':[row('v1',c,c)]}
        def params():
            m=parametricas(p);assert m['validacao'][0]['previsto']==p['validacao'][0]['passos'] and m['cobertura']==1
            assert m['modelo'][0]['args']==[{'papel':'objeto'},{'literal':'fixo'},{'papel':'objeto'}]
            q={**p,'validacao':[row('v1',c,a)]}; z=parametricas(q); assert z['modelo']==m['modelo'] and z['contraexemplos']==1
        def ambiguity():
            q={**p,'treino':[row('t1',a,a)]};assert parametricas(q)['cobertura']==0
            reject(lambda:parametricas({**p,'validacao':[row('v1',a,a)]}))
        def guardrow(id,x,y,extra=None):
            ctx={'x':x,'y':y};
            if extra is not None:ctx['z']=extra
            return {'id':id,'contexto':ctx,'passos':['A' if x and y else 'B']}
        train=[guardrow(str(j),x,y) for j,(x,y) in enumerate([(True,True),(True,False),(False,True),(False,False)])]; r.shuffle(train)
        x,y=r.choice([True,False]),r.choice([True,False]);g={'fatos':['x','y','z'],'treino':train,'validacao':[guardrow('v',x,y,True)]}
        def guards():
            m=guardas_compostas(g);assert m['validacao'][0]['estado']=='correto';assert any(z['condicoes']=={'x':True,'y':True} for z in m['regras'])
        def unknown():
            q={**g,'validacao':[{'id':'v','contexto':{'x':True,'y':None,'z':True},'passos':['A']}]};assert guardas_compostas(q)['cobertura']==0
            reject(lambda:guardas_compostas({**g,'validacao':[dict(train[0],id='v')]}))
        nodes=[a,b,c,'d'];r.shuffle(nodes); edges=[[nodes[j],nodes[k]] for j in range(4) for k in range(j+1,4) if r.random()<.65]; graph={'nos':nodes,'arestas':edges};
        def reach(es):
            p={tuple(e) for e in es}
            for _ in nodes:p|={(x,w) for x,y in p for z,w in p if y==z}
            return p
        def dag():
            m=grafo_receita(graph); order=m['ordem'];assert set(order)==set(nodes) and all(order.index(x)<order.index(y) for x,y in edges)
            assert reach(m['arestas_minimas'])==reach(edges)
            for j in range(len(m['arestas_minimas'])):assert reach(m['arestas_minimas'][:j]+m['arestas_minimas'][j+1:])!=reach(edges)
        def cycle():reject(lambda:grafo_receita({'nos':nodes,'arestas':[[a,b],[b,c],[c,a]]}))
        costs=[r.randrange(1,20) for _ in range(3)]; blocked=r.choice([[],['direta'],['p1'],['p2'],['direta','p1']]);plan={'fatos':['a','b','c'],'atual':{'a':True,'b':False,'c':False},'objetivo':{'c':True,'a':False},'bloqueadas':blocked,'acoes':[{'nome':'direta','requer':['a'],'acrescenta':['c'],'remove':['a'],'custo':costs[0]},{'nome':'p1','requer':['a'],'acrescenta':['b'],'custo':costs[1]},{'nome':'p2','requer':['b'],'acrescenta':['c'],'remove':['a'],'custo':costs[2]}]}
        def repair():
            options=[]
            # Exhaustive independent oracle: positive costs and these monotone transitions need no repeated actions.
            for k in range(4):
                for perm in permutations(plan['acoes'],k):
                    st={'a'};cost=0;ok=True
                    for action in perm:
                        if action['nome'] in blocked or not set(action['requer'])<=st:ok=False;break
                        st.difference_update(action.get('remove',[]));st.update(action['acrescenta']);cost+=action['custo']
                    if ok and 'c' in st and 'a' not in st:options.append(cost)
            m=replanejar(plan)
            if options:assert m['estado']=='plano_encontrado' and m['custo']==min(options) and not set(m['passos'])&set(blocked)
            else:assert m['estado']=='sem_plano_no_modelo'
        def budget():
            m=replanejar({**plan,'max_expansoes':0});assert m['estado']=='busca_incompleta' and m['expansoes']==0
            reject(lambda:replanejar({**plan,'acoes':[dict(plan['acoes'][0],custo=-1)]}))
        def legacy():
            seq=[a,b,a,b,c];m=decompor({'passos':seq,'sub_receitas':{'p':[{'acao':a},{'acao':b}]}});assert m['tokens_compactados']==3
            assert conformidade({'variantes':[seq],'observado':seq[:-1]})['distancia']==1
            assert aceita(descobrir({'demonstracoes':[{'id':'1','passos':seq}]}),seq)
        def identity():
            m=grafo_receita(graph);assert m['evidencia_sha256']==digest(graph) and digest(m)==digest(json.loads(json.dumps(m))) and m['politica']=='somente_simulacao'
        for name,fn in zip(NAMES,(params,ambiguity,guards,unknown,dag,cycle,repair,budget,legacy,identity)):
            try:fn();stats[name]['ok']+=1
            except Exception as e:
                stats[name]['falhas']+=1
                if len(failures)<30:failures.append({'semente':s,'verificador':name,'erro':repr(e)})
    res={'ciclos':n,'semente_inicial':seed,'verificacoes':n*len(NAMES),'resultados':stats,'falhas_exemplo':failures,'segundos':round(time.perf_counter()-start,3),'metodo':'10 verificadores automatizados, cenários sintéticos com sementes; não agentes LLM'}
    path=Path(__file__).resolve().parent.parent/'resultados_locais'/f'bancada_v32_{n}_{seed}.json';path.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(res,ensure_ascii=False));return int(bool(failures))
if __name__=='__main__':sys.exit(run(int(sys.argv[1]),int(sys.argv[2])))
