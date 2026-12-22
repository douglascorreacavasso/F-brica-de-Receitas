"""Bounded contextual tie-break learning for the existing symbolic planner."""
from collections import Counter
from fabrica import digest
from receitas_v31 import obj,nomes

SCHEMA='fabrica.receitas.prior.v1'

def context(d):
    return nomes([d.get('contexto')],1)[0]

def signature(d):
    actions=[{**a,**{k:sorted(a.get(k,[])) for k in ('requer','impede','acrescenta','remove')},
              'custo':a.get('custo',1)} for a in d['acoes']]
    return digest({'fatos':sorted(d['fatos']),'atual':d['atual'],'objetivo':d['objetivo'],
                   'acoes':sorted(actions,key=lambda a:a['nome']),'bloqueadas':sorted(d.get('bloqueadas',[]))})

def weights(model,scenario):
    obj(model)
    if set(model)!={'schema','contexto','experiencias','pesos','hash'} or model['schema']!=SCHEMA:
        raise ValueError('Prior incompatível')
    if digest({k:v for k,v in model.items() if k!='hash'})!=model['hash']:
        raise ValueError('Integridade do prior inválida')
    if context(scenario)!=model['contexto']:
        raise ValueError('Contexto não corresponde ao prior')
    p=model['pesos'];rows=model['experiencias']
    obj(p)
    if len(p)>128 or any(not isinstance(k,str) or not 1<=len(k)<=128 or type(v) is not int or not 1<=v<=8192 for k,v in p.items()):
        raise ValueError('Pesos inválidos')
    if (not isinstance(rows,list) or not 2<=len(rows)<=32 or
        any(not isinstance(h,str) or len(h)!=64 for h in rows) or len(set(rows))!=len(rows)):
        raise ValueError('Experiências inválidas')
    if signature(scenario) in rows:
        raise ValueError('Cenário repetido entre treino e aplicação')
    return p

def aprender_prior(d):
    """Train only from successful simulations. Returns an ordinary catalog candidate."""
    from receitas_v32 import replanejar
    obj(d)
    name=context(d); examples=d.get('treino')
    if not isinstance(examples,list) or not 2<=len(examples)<=32:
        raise ValueError('Treino exige de 2 a 32 cenários')
    counts=Counter();seen=set()
    for scenario in examples:
        obj(scenario)
        if 'prior_navegacao' in scenario:raise ValueError('Treino parte sempre do baseline')
        key=signature(scenario)
        if key in seen:raise ValueError('Cenário de treino duplicado')
        seen.add(key)
        r=replanejar({**scenario,'max_expansoes':min(scenario.get('max_expansoes',1000),1000)})
        if r['estado']!='plano_encontrado' or not r['passos']:
            raise ValueError('Treino exige só planos encontrados e não vazios')
        counts.update(set(r['passos']))
        if len(counts)>128:raise ValueError('Mais de 128 ações aprendidas')
    model={'schema':SCHEMA,'contexto':name,'experiencias':sorted(seen),'pesos':dict(sorted(counts.items()))}
    model['hash']=digest(model)
    return {'estado_publicacao':'candidato','tipo':'prior_replanejamento','versao':'1.0',
            'modelo':model,'politica':'somente_simulacao',
            'aviso':'Prior contextual usado apenas para desempate de planos de mesmo custo acumulado.'}
