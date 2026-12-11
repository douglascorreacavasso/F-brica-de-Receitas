"""Comparação pareada determinística dos motores; entradas e oráculos idênticos."""

import sys as _sys
from pathlib import Path as _Path
_base = _Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_base / 'src'))
(_base / 'resultados_locais').mkdir(exist_ok=True)
import json,random,string,time
from pathlib import Path
import mrc,mrc_v28_original as anterior
from estresse_10mil import _palavra

def caso(i):
    rng=random.Random(104729*i+5); ops=list(mrc.OPS_TEXTO); seq=tuple(rng.choice(ops) for _ in range(rng.randint(1,3))); ruido=rng.choice([0,0,.05,.1]); palavras=sorted({_palavra(rng) for _ in range(30)})[:16]; ex=[]
    for w in palavras:
        s=mrc.aplicar(seq,w)
        if rng.random()<ruido:s+=rng.choice(string.ascii_lowercase)
        ex.append((w,s))
    novos=[_palavra(rng) for _ in range(40)]; scores=[]
    for mod in (anterior,mrc):
        h=mod.MotorReceitas(semente=i).sintetizar(ex,max_passos=4)
        scores.append(bool(h) and h.estado!='rejeitado' and all(mod.aplicar(h.passos,w)==mrc.aplicar(seq,w) for w in novos))
    return scores
if __name__=='__main__':
    from multiprocessing import Pool
    t=time.perf_counter()
    with Pool(6) as p: res=p.map(caso,range(20000,30000),chunksize=50)
    r={'casos_pareados':len(res),'anterior':sum(a for a,b in res),'novo':sum(b for a,b in res),'melhorias':sum(not a and b for a,b in res),'regressoes':sum(a and not b for a,b in res),'segundos':round(time.perf_counter()-t,2),'observacao':'Sementes 20000–29999; ordenação estável; não diretamente comparável ao relatório histórico.'}
    (Path(__file__).resolve().parent.parent/'resultados_locais'/'comparacao_v29.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8'); print(r)
