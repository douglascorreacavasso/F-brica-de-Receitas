"""Independent synthetic recipe replanning proof: new topologies, names and budgets."""
from collections import defaultdict
import heapq
import json
import random

from fabrica import digest
from receitas_aprendizado import aprender_prior
from receitas_v32 import replanejar

CTX='fluxo-tecnico-reserva'

def action(n,req=(),add=(),cost=1,block=(),remove=()):
    return dict(nome=n,requer=list(req),acrescenta=list(add),custo=cost,impede=list(block),remove=list(remove))

def scenario(family,seed):
    r=random.Random(seed)
    n=5+seed%7
    facts={'origem','inspecao','liberado','pendente','pronto','alternativo','conferido'}|{f'd{i}' for i in range(n)}
    begin={'origem','pendente'} if family!='treino' else {'origem'}
    a=[]
    if family=='treino':
        a=[action('z_inspecionar',['origem'],['inspecao']),action('z_registrar',['inspecao'],['liberado'])]
        for i in range(n%4):
            a.append(action(f't{i}',['origem'],[f'd{i}'],cost=3+i))
        goal={'liberado':True}
    else:
        if family=='retencao':
            a=[action('z_inspecionar',['origem'],['inspecao']),action('z_registrar',['inspecao'],['liberado'],remove=['pendente']),
               action('m_constatar',['origem'],['conferido'],cost=3),action('m_fechar',['conferido'],['liberado'],remove=['pendente'])]
        elif family=='troca':
            a=[action('z_inspecionar',['origem'],['inspecao']),action('z_registrar',['inspecao'],['conferido']),
               action('a_liberar',['origem'],['pronto']),action('a_reconciliar',['pronto'],['liberado'],remove=['pendente'])]
        elif family=='nomes_ineditos':
            a=[action(f'n_{seed}_limpar',['origem'],['alternativo'],remove=['pendente']),
               action(f'n_{seed}_validar',['alternativo'],['liberado'],block=['pendente'])]
        else:
            a=[action('z_inspecionar',['origem'],['inspecao']),action('z_registrar',['inspecao'],['liberado'],remove=['pendente']),
               action('a_contingencia',['origem'],['alternativo'],cost=1),action('a_confirmar',['alternativo'],['liberado'],remove=['pendente'])]
        for i in range(n):
            # Trees/DAGs and variable costs; unrelated facts alter search branching.
            req=['origem'] if i<2 or r.random()<.30 else [f'd{r.randrange(i)}']
            a.append(action(f'detour_{i:02d}',req,[f'd{i}'],cost=r.choice([1,1,2,3])))
        goal={'liberado':True,'pendente':False}
    blocked=[]
    if family=='contingencia':blocked=['z_registrar']+(['a_confirmar'] if seed%3==0 else [])
    if family=='retencao' and seed%5==0:blocked=['z_inspecionar']
    r.shuffle(a)
    return dict(contexto=CTX,fatos=sorted(facts),acoes=a,objetivo=goal,
                atual={k:k in begin for k in sorted(facts)},bloqueadas=blocked,max_expansoes=8192)

def replay(d,names):
    by={a['nome']:a for a in d['acoes']}; state={x for x,v in d['atual'].items() if v}; cost=0
    for n in names:
        a=by[n]; assert n not in d['bloqueadas'] and set(a['requer'])<=state and not set(a['impede'])&state
        state=(state-set(a['remove']))|set(a['acrescenta']);cost+=a['custo']
    assert all((k in state)==v for k,v in d['objetivo'].items())
    return cost

def oracle(d):
    active=[a for a in d['acoes'] if a['nome'] not in d['bloqueadas']]
    start=frozenset(k for k,v in d['atual'].items() if v)
    q=[(0,0,start)];dist={start:0};serial=0
    while q:
        cost,_,s=heapq.heappop(q)
        if cost!=dist[s]:continue
        if all((k in s)==v for k,v in d['objetivo'].items()):return cost
        for a in active:
            if not set(a['requer'])<=s or set(a['impede'])&s:continue
            delta=(s-set(a['remove']))|set(a['acrescenta'])
            n=cost+a['custo']
            if n<dist.get(delta,float('inf')):
                serial+=1;dist[delta]=n;heapq.heappush(q,(n,serial,delta))
    return None

def structural_prior(model,d):
    target=set(d['objetivo'].items());w={}
    eligible=[a for a in d['acoes'] if a['nome'] not in d['bloqueadas']]
    for value in (4,2,1):
        new=set()
        for a in eligible:
            effects={(k,True) for k in a['acrescenta']}|{(k,False) for k in a['remove']}
            if effects & target and a['nome'] not in w:
                w[a['nome']]=value
                new|={(k,True) for k in a['requer']}|{(k,False) for k in a['impede']}
        target=new
    q={k:v for k,v in model.items() if k!='hash'}|{'pesos':w};q['hash']=digest(q)
    return q

def main():
    train=[scenario('treino',i) for i in range(4)]
    model=aprender_prior({'contexto':CTX,'treino':train})['modelo']
    assert model['pesos']=={'z_inspecionar':4,'z_registrar':4}
    rows=defaultdict(lambda:defaultdict(dict))
    changed=defaultdict(int)
    for f,offset in zip(('retencao','troca','nomes_ineditos','contingencia'),(111,339,700,911)):
        for j in range(18):
            d=scenario(f,offset+j); ideal=oracle(d)
            for cap in (8,24,8192):
                resolutions={
                    'nativo':replanejar(d|{'max_expansoes':cap}),
                    'aprendido':replanejar(d|{'max_expansoes':cap,'prior_navegacao':model}),
                    'regra_relevancia':replanejar(d|{'max_expansoes':cap,'prior_navegacao':structural_prior(model,d)})}
                for mode,o in resolutions.items():
                    q=rows[f][cap].setdefault(mode,{'found':0,'inconclusive':0,'expansions':0,'no_plan':0})
                    q['expansions']+=o['expansoes']
                    if o['estado']=='plano_encontrado':
                        assert replay(d,o['passos'])==ideal==o['custo']
                        q['found']+=1
                    elif o['estado']=='busca_incompleta':q['inconclusive']+=1
                    else:
                        assert ideal is None;q['no_plan']+=1
                    if cap==8192:assert o['estado']!='busca_incompleta'
                changed[f]+=int(resolutions['nativo']['estado']!=resolutions['aprendido']['estado'])
    print(json.dumps({'train':4,'holdout':72,'families':rows,'learned_vs_native_status_changes':changed,
                      'same_guards_and_budgets':True,'cost_and_replay_failures':0,
                      'scope':'synthetic; strong comparator deterministic relevance, same tie-break implementation'},indent=2))
if __name__=='__main__':main()

