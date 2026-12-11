"""Deterministic property-based adversarial checks; no LLM agents."""

import sys as _sys
from pathlib import Path as _Path
_base = _Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_base / 'src'))
(_base / 'resultados_locais').mkdir(exist_ok=True)
import json, random, time, sys, tempfile, itertools
from pathlib import Path
from collections import deque
from receitas_v31 import aprender_acoes,condicionais,conformidade,decompor
from receitas_v30 import descobrir,aceita,sintetizar_refinado,OPS
from fabrica import Catalogo,digest
from mrc import MotorReceitas,Acao,aplicar
NAMES=('efeitos','abstencao','contradicao','guardas','isolamento','alinhamento','otimalidade','macros','ciclos','legado','orcamento','catalogo')
def reject(fn):
    try: fn()
    except ValueError:return
    raise AssertionError('entrada inválida aceita')
def oracle(a,b):
    # Independent exhaustive shortest path over index pairs.
    q=deque([(0,0,0)]); best={(0,0):0}
    while q:
        i,j,c=q.popleft()
        if c!=best[i,j]:continue
        for di,dj,k in ((1,0,1),(0,1,1),(1,1,int(i>=len(a) or j>=len(b) or a[i]!=b[j]))):
            x,y=i+di,j+dj
            if x<=len(a) and y<=len(b) and c+k<best.get((x,y),999):best[x,y]=c+k;q.append((x,y,c+k))
    return best[len(a),len(b)]
def run(n,seed):
    t=time.perf_counter(); stats={k:{'ok':0,'falhas':0} for k in NAMES}; failures=[]; checks=0
    with tempfile.TemporaryDirectory() as td:
        cat=Catalogo(Path(td)/'catalogo.db')
        for i in range(n):
            r=random.Random(seed+i); f=[f'f{j}_{r.randrange(1000)}' for j in range(4)]; a,b,c,d=f; action='op'+str(r.randrange(10**8));
            def st(*yes):return {k:k in yes for k in f}
            def obs(id,pre,ok,pos=None):return {'id':id,'acao':action,'antes':st(*pre),'sucesso':ok,**({'depois':st(*pos)} if ok else {})}
            data={'fatos':f,'treino':[obs('t1',[a],True,[a,b]),obs('t2',[a,c],True,[a,b,c]),obs('t3',[a,d],True,[a,b,d]),obs('t4',[],False)],'validacao':[obs('v1',[a,c,d],True,[a,b,c,d]),obs('v2',[b],False)]}
            def effects():
                m=aprender_acoes(data); p=m['modelos'][action]; assert p['requer']==[a] and p['impede']==[b] and p['acrescenta']==[b] and m['validacao'][0]['estado']=='correto'; assert m['validacao'][1]['estado']=='abstencao'
                if i%2==0:
                    # Invert the effect: successful removal of b.
                    x={'fatos':f,'treino':[obs('t1',[a,b],True,[a]),obs('t2',[a,b,c],True,[a,c]),obs('t3',[a,b,d],True,[a,d])],'validacao':[obs('v1',[a,b,c,d],True,[a,c,d])]}; p=aprender_acoes(x);assert p['modelos'][action]['remove']==[b] and p['validacao'][0]['estado']=='correto'
            def abstain():
                x={**data,'validacao':[obs('v1',[a,b,c],True,[a,b,c])]}; assert aprender_acoes(x)['cobertura']==0
                y={**data,'validacao':[{'id':'x','acao':action,'antes':{a:True},'sucesso':False}]};reject(lambda:aprender_acoes(y))
            def contradiction():
                x={**data,'treino':data['treino']+[obs('t5',[a],True,[a])]};m=aprender_acoes(x); assert not m['modelos'][action]['consistente'] and m['cobertura']==0
                x={**data,'validacao':[obs('v1',[a,c,d],False)]};assert aprender_acoes(x)['contraexemplos']==1
            def guards():
                def row(id,pre,s):return {'id':id,'contexto':st(*pre),'passos':[s]}
                x={'fatos':f,'treino':[row('1',[a],'A'),row('2',[],'B'),row('3',[a,b],'A'),row('4',[b],'B')],'validacao':[row('5',[a,c],'A'),row('6',[d],'B')]};m=condicionais(x); assert m['cobertura']==1 and m['contraexemplos']==0
                x['validacao'][0]['passos']=['B'];m2=condicionais(x);assert m2['regras']==m['regras'] and m2['contraexemplos']==1
                # Add ambiguous guards from perfectly correlated evidence.
                y={'fatos':f,'treino':[row('1',[a,b],'A'),row('2',[],'B')],'validacao':[row('3',[a],'A')]};assert condicionais(y)['cobertura']==0
            def iso():
                x={**data,'validacao':[obs('v1',[a],True,[a,b])]};reject(lambda:aprender_acoes(x));x={**data,'validacao':[obs('t1',[a,c,d],True,[a,b,c,d])]};reject(lambda:aprender_acoes(x))
            alphabet=['a','b','c','d']; seq=[r.choice(alphabet) for _ in range(r.randrange(0,7))]; variants=[[r.choice(alphabet) for _ in range(r.randrange(1,7))] for _ in range(r.randrange(1,4))]; model=None
            def alignment():
                nonlocal model
                model=conformidade({'observado':seq,'variantes':variants}); orig=[];new=[]; cost=0
                for edit in model['edicoes']:
                    if 'de' in edit:orig.append(edit['de'])
                    if 'para' in edit:new.append(edit['para'])
                    cost+=edit['op']!='igual'
                assert orig==seq and new==model['variante'] and cost==model['distancia'] and new in variants
            def optimal():
                m=model or conformidade({'observado':seq,'variantes':variants}); scores={tuple(v):oracle(seq,v) for v in variants}; assert m['distancia']==min(scores.values()) and m['empates']==sum(v==m['distancia'] for v in scores.values())
            def macros():
                library={'p':[{'acao':'a'},{'acao':'b'}],'q':[{'macro':'p'},{'acao':'c'}]}; seq2=['a','b','c']*r.randrange(1,5)+['d'];m=decompor({'passos':seq2,'sub_receitas':library}); out=[]
                for token in m['compactado']:out.extend([token['acao']] if 'acao' in token else (['a','b'] if token['macro']=='p' else ['a','b','c']))
                assert out==seq2 and m['tokens_compactados']==(len(seq2)-1)//3+1
                # Overlap: greedy longest first is suboptimal, DP must choose two macros.
                x=decompor({'passos':['a','b','c','d','e','f'],'sub_receitas':{'l':[{'acao':z} for z in 'abcd'],'s':[{'acao':z} for z in 'abc'],'t':[{'acao':z} for z in 'def']}});assert x['tokens_compactados']==2
            def cycles():
                reject(lambda:decompor({'passos':seq,'sub_receitas':{'p':[{'macro':'q'}],'q':[{'macro':'p'}]}}));reject(lambda:decompor({'passos':seq,'sub_receitas':{'p':[{'macro':'missing'}]}}))
            def legacy():
                x=str(r.randrange(10**9)); s=' aB'+x+' ';t=' Cd'+x+' ';m=sintetizar_refinado({'treino':[[s,s.strip().upper()]],'validacao':[[t,t.strip().upper()]],'operacoes':['aparar','maiusculas','minusculas'],'max_passos':2});assert m['acerto_validacao']==1 and aplicar(m['passos'],t,OPS)==t.strip().upper()
                dem=descobrir({'demonstracoes':[{'id':'1','passos':['a',x,'b']},{'id':'2','passos':['a',x,'c']}]});assert aceita(dem,['a',x,'b']) and not aceita(dem,['a','b'])
            def budget():
                m=sintetizar_refinado({'treino':[['a','a']],'validacao':[['b','b']],'operacoes':['maiusculas'],'max_candidatos':1,'sondas':['aB']});assert m['estado']=='busca_incompleta' and m['limite_atingido']
                reject(lambda:condicionais({'fatos':f,'treino':[{'id':'1','contexto':st(a),'passos':['A']},{'id':'2','contexto':st(a),'passos':['B']}],'validacao':[{'id':'3','contexto':st(b),'passos':['A']}]}))
            def persist():
                nonlocal checks
                m=model or conformidade({'observado':seq,'variantes':variants});assert digest(m)==digest(json.loads(json.dumps(m)))
                if i%100==0:
                    h=cat.salvar(m); assert cat.salvar(m)==h and any(x['id']==h for x in cat.listar());checks+=1
            for name,fn in zip(NAMES,(effects,abstain,contradiction,guards,iso,alignment,optimal,macros,cycles,legacy,budget,persist)):
                try:fn();stats[name]['ok']+=1
                except Exception as e:
                    stats[name]['falhas']+=1
                    if len(failures)<100:failures.append({'ciclo':i,'semente':seed+i,'verificador':name,'erro':repr(e)})
    result={'ciclos':n,'verificacoes':n*len(NAMES),'resultados':stats,'falhas_exemplo':failures,'semente_inicial':seed,'roundtrips_sqlite':checks,'segundos':round(time.perf_counter()-t,3),'metodo':'12 verificadores automatizados, casos sintéticos determinísticos, sem agentes LLM; roundtrip SQLite a cada 100 ciclos'}
    dest=Path(__file__).resolve().parent.parent/'resultados_locais'/f'bancada_v31_{n}_{seed}.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False));return int(bool(failures))
if __name__=='__main__':sys.exit(run(int(sys.argv[1]) if len(sys.argv)>1 else 100000,int(sys.argv[2]) if len(sys.argv)>2 else 80000))
