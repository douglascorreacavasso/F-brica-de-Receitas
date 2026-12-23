"""Optional consumer: explicit artificial boolean transition review; no action execution."""
import re
from collections import deque,defaultdict
from motriz_aprendiz import motor,p_ver
from receitas_v32 import replanejar
from fabrica import digest

def validate(d):
    if type(d) is not dict or set(d)!={'schema','origem','fatos','treino','validacao','atual','objetivo'} or d['schema']!='receitas.aprendiz.observado/1' or d['origem']!='artificial':
        raise ValueError('Somente observações booleanas artificiais explícitas')
    def names(xs,lo=1,hi=12):
        if type(xs) is not list or not lo<=len(xs)<=hi or any(type(x) is not str or not re.fullmatch(r'[a-z][a-z0-9_]{0,31}',x) for x in xs) or len(set(xs))!=len(xs):
            raise ValueError('Nomes simbólicos simples exigidos')
        return set(xs)
    F=names(d['fatos'],2,12)
    def state(x):
        if type(x) is not dict or set(x)!=F or any(type(v) is not bool for v in x.values()):
            raise ValueError('Estado booleano completo; desconhecido não é falso')
        return frozenset(k for k,v in x.items() if v)
    current=state(d['atual']);goal=names(d['objetivo'],1,len(F))
    if not goal<=F:raise ValueError('Objetivo fora dos fatos')
    seen=set();rows=[];groups=[];actions=set()
    for split in ('treino','validacao'):
        src=d[split]
        if type(src) is not list or not 1<=len(src)<=256:raise ValueError('Treino e validação de 1–256 pares')
        local=[]
        for row in src:
            if type(row) is not dict or set(row)!={'id','acao','antes','sucesso','depois'}:raise ValueError('Par incompleto ou campo extra')
            ident=names([row['id']],1,1).pop();a=names([row['acao']],1,1).pop()
            if ident in seen or type(row['sucesso']) is not bool:raise ValueError('ID repetido ou sucesso não booleano')
            seen.add(ident);actions.add(a)
            before=state(row['antes'])
            if row['sucesso']:after=state(row['depois'])
            elif row['depois'] is None:after=None
            else:raise ValueError('Falha deve ter depois=null, sem inferir efeito')
            local.append((ident,a,before,row['sucesso'],after))
        groups.append(local)
    if len(actions)>32:raise ValueError('Até 32 ações simbólicas')
    tr,va=groups
    if {(a,p) for _,a,p,_,_ in tr}&{(a,p) for _,a,p,_,_ in va}:raise ValueError('Vazamento: ação/estado repetido entre partições')
    return F,tr,va,current,goal

def _spec(F,rows):
    def state(x):return {k:k in x for k in sorted(F)}
    def row(t):
        i,a,b,ok,c=t;return {'id':i,'acao':a,'antes':state(b),'sucesso':ok,'depois':state(c) if ok else None}
    return [row(r) for r in rows]

def _plan(F,cur,goal,models):
    return replanejar({'fatos':sorted(F),'atual':{k:k in cur for k in F},'objetivo':{k:True for k in goal},'acoes':models,'max_expansoes':2000})

def review(d):
    F,tr,va,cur,goal=validate(d)
    base={'tipo':'aprendiz_observado','estado_publicacao':'candidato_nao_catalogavel','politica':'somente_simulacao','executado':False,'promovido':False,'evidencia_sha256':digest(d)}
    observed=defaultdict(set)
    for _,a,p,ok,q in tr+va:observed[a,p].add((ok,q))
    conflicts=[(a,sorted(p)) for (a,p),v in observed.items() if len(v)!=1]
    if conflicts:return {**base,'estado':'abstencao','motivo':'transicoes_ambiguas','conflitos':conflicts,'passos':None,'aprendiz_bruto':None,'controle_nativo':None,'manual_parcial':None}
    def donor_rows(rows):return [{'acao':a,'antes':sorted(p),'deu_certo':ok,**({'depois':sorted(q)} if ok else {})} for _,a,p,ok,q in rows]
    raw=motor.executar({'fatos':sorted(F),'exemplos':donor_rows(tr),'conferencia':donor_rows(va),'atual':sorted(cur),'objetivo':sorted(goal)})
    if 'erro' in raw:return {**base,'estado':'abstencao','motivo':'donor_rejeitou','passos':None,'aprendiz_bruto':raw,'controle_nativo':None,'manual_parcial':None}
    learned=p_ver.aprender_acoes({'fatos':sorted(F),'treino':_spec(F,tr),'validacao':_spec(F,va)})
    models=learned['modelos'];valid_by=defaultdict(list)
    for item in learned['validacao']:valid_by[item['acao']].append(item['estado'])
    eligible={a for a,m in models.items() if m['consistente'] and m['sucessos_treino']>=2 and len({p for _,n,p,ok,_ in tr if n==a and ok})>=2 and 'correto' in valid_by[a] and 'contraexemplo' not in valid_by[a]}
    def native_model(a,m):return {'nome':a,**{k:m[k] for k in ('requer','impede','acrescenta','remove')}}
    native=_plan(F,cur,goal,[native_model(a,m) for a,m in models.items() if m['consistente']])
    manual={}
    for _,a,p,ok,q in tr:
        if ok and a not in manual:manual[a]={'nome':a,'requer':sorted(p),'impede':sorted(F-p),'acrescenta':sorted(q-p),'remove':sorted(p-q)}
    partial=_plan(F,cur,goal,list(manual.values()))
    # All edges are exact observed, successful transitions of eligible actions.
    edges=defaultdict(list);witness={}
    for i,a,p,ok,q in tr+va:
        if ok and a in eligible:
            edges[p].append((a,q,i));witness.setdefault((p,a),(q,i))
    def verify(steps):
        s=cur;trace=[]
        for a in steps:
            if (s,a) not in witness:return None
            nxt,i=witness[s,a];trace.append({'acao':a,'antes':sorted(s),'depois':sorted(nxt),'testemunho':i});s=nxt
        return trace if goal<=s else None
    raw_steps=raw['passos'] if raw['estado']=='plano_encontrado' else None
    trace=verify(raw_steps) if raw_steps is not None else None
    selected='aprendiz_verificado'
    if trace is None:
        q=deque([(cur,())]);seen={cur};selected='revisao_grafo_observado'
        while q:
            s,path=q.popleft()
            if goal<=s:trace=verify(path);break
            for a,x,i in sorted(edges[s],key=lambda t:(t[0],sorted(t[1]),t[2])):
                if x not in seen:seen.add(x);q.append((x,path+(a,)))
    def result_plan(x):return x.get('passos') if x['estado']=='plano_encontrado' else None
    detail={**base,'aprendiz_bruto':raw,'controle_nativo':result_plan(native),'manual_parcial':result_plan(partial),'acoes_elegiveis':sorted(eligible),'modelos_observados':models,'validacao':learned['validacao']}
    if trace is None:return {**detail,'estado':'abstencao','motivo':'sem_sequencia_com_testemunhos','passos':None}
    return {**detail,'estado':'sequencia_observada_verificada','origem_plano':selected,'passos':[x['acao'] for x in trace],'testemunhos':trace,'estado_final':trace[-1]['depois'] if trace else sorted(cur)}

if __name__=='__main__':
    import json,sys
    from desktop_core import processar
    try:
        payload=sys.stdin.read(2_000_001)
        if len(payload)>2_000_000:raise ValueError('Entrada acima do limite')
        print(json.dumps(processar('aprendiz_observado',json.loads(payload)),ensure_ascii=False,allow_nan=False))
    except (ValueError,TypeError,KeyError) as exc:
        print(json.dumps({'erro':str(exc)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
