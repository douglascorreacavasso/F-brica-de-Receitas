"""Compatibilidade local reimplementada; não é o módulo original ausente."""
import numpy as np

def detrend(x):
    x=np.asarray(x,dtype=float)
    if x.ndim!=1: raise ValueError('série unidimensional esperada')
    if len(x)<2: return x.copy()
    t=np.arange(len(x),dtype=float); t-=t.mean()
    valid=np.isfinite(x)
    if valid.sum()<2: return x.copy()
    a,b=np.polyfit(t[valid],x[valid],1)
    return x-(a*t+b)

def valid_corr(a,b):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.shape!=b.shape: raise ValueError('dimensões incompatíveis')
    ok=np.isfinite(a)&np.isfinite(b); a,b=a[ok],b[ok]
    if len(a)<3: return 0.0
    a=a-a.mean(); b=b-b.mean(); d=np.linalg.norm(a)*np.linalg.norm(b)
    return float(np.clip(np.dot(a,b)/d,-1,1)) if d>0 and np.isfinite(d) else 0.0

def period_candidates(x,max_period=32):
    # Compatibilidade de interface, sem equivalência demonstrada com o legado.
    from mcr_melhorias import _candidatos
    return _candidatos(detrend(x),max_period,.6,.5)
