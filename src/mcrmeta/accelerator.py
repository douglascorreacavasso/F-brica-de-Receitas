"""Adaptador de referência CPU/CUDA; não corresponde ao original ausente."""
import numpy as np
class Accelerator:
    def __init__(self,device='cpu'): self.device=device
    def window_correlation(self,x,p):
        x,p=np.asarray(x,dtype=float),np.asarray(p,dtype=float)
        if len(p)<2 or len(p)>len(x): return np.array([])
        if self.device=='cuda':
            from mcr_melhorias import correlacao_gpu32
            r=correlacao_gpu32(x,p)
            if r is None: raise RuntimeError('CUDA indisponível')
            return r
        pc=p-p.mean(); pn=np.linalg.norm(pc)
        out=[]
        for i in range(0,len(x)-len(p)+1,32768):
            w=np.lib.stride_tricks.sliding_window_view(x[i:i+32768+len(p)-1],len(p)); c=w-w.mean(axis=1,keepdims=True); d=np.linalg.norm(c,axis=1)*pn
            out.append(np.divide(c@pc,d,out=np.zeros(len(w)),where=d>0))
        return np.concatenate(out)
