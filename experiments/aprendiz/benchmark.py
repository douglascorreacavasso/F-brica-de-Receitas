"""Independent truth simulator over explicit boolean sets; actions are labels only."""
import hashlib,itertools,json,pathlib,sys
from desktop_core import processar
ROOT=pathlib.Path(__file__).parent
P=json.loads((ROOT/'protocol.json').read_text())
def rule(req=(),forbid=(),add=(),remove=()):
    return tuple(map(frozenset,(req,forbid,add,remove)))
def spec(f):
    if f=='dev_chain':return ['ready','stage','done','tag','alt'],{'a_stage':rule(['ready'],['stage'],['stage']),'b_finish':rule(['stage'],['done'],['done'])},{'ready'},{'done'}
    if f=='dev_interlock':return ['ready','closed','done','tag','alt'],{'a_open':rule(['closed'],[],[],['closed']),'b_complete':rule(['ready'],['closed','done'],['done'])},{'ready','closed'},{'done'}
    if f=='fork_join':return ['ready','left','right','goal','tag','alt'],{'a_left':rule(['ready'],['left'],['left']),'b_right':rule(['ready'],['right'],['right']),'c_finish':rule(['left','right'],['goal'],['goal'])},{'ready'},{'goal'}
    if f=='remove_token':return ['ready','pending','reviewed','goal','tag','alt'],{'a_review':rule(['ready','pending'],['reviewed'],['reviewed'],['pending']),'b_finish':rule(['reviewed'],['pending','goal'],['goal'])},{'ready','pending'},{'goal'}
    if f=='negative_guard':return ['ready','block','done','tag','alt','pad'],{'a_fast':rule(['ready'],['block','done'],['done']),'b_clear':rule(['block'],['done'],[],['block']),'c_safe':rule(['ready','alt'],['done'],['done'])},{'ready','block'},{'done'}
    if f in ('unseen_state','ambiguous_pair','validation_conflict'):return ['ready','done','tag','alt'],{'a_finish':rule(['ready'],['done'],['done'])},{'ready'},{'done'}
    if f=='unreachable':return ['ready','goal','tag','alt'],{'a_decorate':rule(['ready'],['tag'],['tag'])},{'ready'},{'goal'}
    raise ValueError(f)
def apply(s,a,rs):
    if a not in rs:return None
    req,forbid,add,remove=rs[a]
    if not req<=s or forbid&s:return None
    return (s-remove)|add
def verify(s,steps,goal,rs):
    if steps is None:return False
    for a in steps:
        s=apply(s,a,rs)
        if s is None:return False
    return goal<=s
def fixture(f,i):
    facts,rs,start,goal=spec(f);start=frozenset(start|({'tag'} if i&1 else set())|({'alt'} if i&2 else set()))
    def state(x):return {k:k in x for k in facts}
    states=[frozenset(k for k,b in zip(facts,bits) if b) for bits in itertools.product([False,True],repeat=len(facts))]
    tr=[];va=[]
    for a in sorted(rs):
        good=[];bad=[]
        for s in states:
            if f=='unseen_state' and s==start:continue
            ans=apply(s,a,rs)
            (good if ans is not None else bad).append((s,ans))
        def key(t):return hashlib.sha256((f+a+','.join(sorted(t[0]))).encode()).hexdigest()
        for group in (good,bad):
            group.sort(key=key)
            take=max(1,len(group)//3) if len(group)>2 else 1 if group else 0
            for dest,subset in ((va,group[:take]),(tr,group[take:])):
                for s,q in subset:
                    dest.append({'id':('v' if dest is va else 't')+str(len(dest)), 'acao':a,'antes':state(s),'sucesso':q is not None,'depois':state(q) if q is not None else None})
    if f=='ambiguous_pair':
        r=next(x for x in tr if x['sucesso']);tr.append({**r,'id':'ambiguous','sucesso':False,'depois':None})
    if f=='validation_conflict':
        r=next(x for x in va if x['sucesso']);r['sucesso']=False;r['depois']=None
    return {'schema':'receitas.aprendiz.observado/1','origem':'artificial','fatos':facts,'treino':tr,'validacao':va,'atual':state(start),'objetivo':sorted(goal)},rs,start,goal
def check_witness(d,r):
    by={x['id']:x for x in d['treino']+d['validacao']}
    cur=sorted(k for k,v in d['atual'].items() if v)
    for t in r.get('testemunhos',[]):
        row=by[t['testemunho']]
        assert row['sucesso'] and row['acao']==t['acao'] and t['antes']==cur==sorted(k for k,v in row['antes'].items() if v)
        assert t['depois']==sorted(k for k,v in row['depois'].items() if v)
        cur=t['depois']
    return set(d['objetivo'])<=set(cur) and len(r.get('testemunhos',[]))==len(r.get('passos') or [])
def run(split):
    fam=P['dev_families'] if split=='dev' else P['holdout_families']['supported']+P['holdout_families']['must_abstain']
    supported=set(fam if split=='dev' else P['holdout_families']['supported'])
    rows=[]
    for f in fam:
        for i in range(P['variants_each_family']):
            d,rs,s,g=fixture(f,i)
            r=processar('aprendiz_observado',d)
            raw=r.get('aprendiz_bruto') or {}
            methods={'A':r.get('manual_parcial'),'B':r['passos'],'C_raw':raw.get('passos') if raw.get('estado')=='plano_encontrado' else None,'C_native':r.get('controle_nativo')}
            out={k:dict(steps=v,proposed=v is not None,truth_valid=verify(s,v,g,rs)) for k,v in methods.items()}
            b=out['B'];assert r['executado'] is False and r['promovido'] is False
            b['witness_valid']=check_witness(d,r) if b['proposed'] else False
            b['source']=r.get('origem_plano');b['reason']=r.get('motivo')
            rows.append({'family':f,'variant':i,'expect_supported':f in supported,**out})
    agg={}
    for k in ('A','B','C_raw','C_native'):
        agg[k]={'supported_correct':sum(x['expect_supported'] and x[k]['truth_valid'] for x in rows),'proposed_invalid':sum(x[k]['proposed'] and not x[k]['truth_valid'] for x in rows),'unsupported_proposals':sum(not x['expect_supported'] and x[k]['proposed'] for x in rows),'abstained':sum(not x[k]['proposed'] for x in rows)}
    b=agg['B'];a=agg['A']
    gates={'coverage':b['supported_correct']>=P['gate']['B_correct_supported_at_least'],'gain_manual_partial':b['supported_correct']-a['supported_correct']>=P['gate']['B_gain_over_A_at_least'],'no_wrong':b['proposed_invalid']==0 and all(not x['B']['proposed'] or x['B']['witness_valid'] for x in rows),'unsupported_abstention':b['unsupported_proposals']==0,'revised_guard':sum(x['family']=='negative_guard' and x['B']['source']=='revisao_grafo_observado' and x['B']['truth_valid'] for x in rows)>=1}
    return {'split':split,'protocol_sha256':hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest(),'rows':rows,'aggregate':agg,'gate':gates if split=='holdout' else None,'passed':all(gates.values()) if split=='holdout' else None,'promoted':False}
if __name__=='__main__':
    split=sys.argv[1];r=run(split);(ROOT/(split+'-result.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'}))
