"""Bounded symbolic software-analysis plans, no external execution or arbitrary action names."""
import hashlib,json,os,subprocess,shutil,uuid
from pathlib import Path
from creative_core import digest,write
from desktop_core import processar
ROOT=Path(__file__).resolve().parent/"vendor"/"cain-r24"
SCENARIOS={
 "analisar_tabela":[("ler","entrada","lido",1),("normalizar","lido","limpo",1),("normalizar_revisao","lido","limpo",2),("validar","limpo","validado",1),("validar_amostra","limpo","validado",2),("resumir","validado","feito",1)],
 "auditar_json":[("ler","entrada","lido",1),("normalizar","lido","limpo",1),("normalizar_revisao","lido","limpo",2),("validar","limpo","validado",1),("validar_amostra","limpo","validado",2),("resumir","validado","feito",1)]
}
def data(s):
 if s not in SCENARIOS:raise ValueError("Cenario de software desconhecido")
 return {"inicio":["entrada"],"objetivo":["feito"],"acoes":[{"nome":a,"requer":[b],"acrescenta":[c],"custo":d} for a,b,c,d in SCENARIOS[s]]}
def run(file,payload):
 for rel,h in json.loads((ROOT/"MANIFEST.json").read_text(encoding="utf8")).items():
  p=(ROOT/rel).resolve()
  if not p.is_relative_to(ROOT.resolve()) or hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError("CAIN integrity")
 if hashlib.sha256((ROOT/"receiver-neural-v2.cjs").read_bytes()).hexdigest()!="3b4c6d3e193c0aa6173d304dc0a003088edb12847f9fe3d2d74294a02c3c3075":raise ValueError("CAIN MLP integrity")
 node=shutil.which("node")
 if not node:raise RuntimeError("Node local unavailable")
 r=subprocess.run([node,str(file)],input=json.dumps(payload),text=True,encoding="utf8",capture_output=True,timeout=12,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 if r.returncode:raise ValueError("CAIN request or receipt invalid")
 return json.loads(r.stdout)
def validate(s,path):
 d=data(s);catalog={a["nome"]:a for a in d["acoes"]};state={"entrada"};cost=0
 if type(path) is not list or not 1<=len(path)<=6 or any(x not in catalog for x in path) or len(set(path))!=len(path):raise ValueError("Invalid path")
 for step in path:
  a=catalog[step]
  if not set(a["requer"])<=state:raise ValueError("Precondition")
  state.update(a["acrescenta"]);cost+=a["custo"]
 if "feito" not in state or cost>6:raise ValueError("Goal or cost")
 native=processar("planejar",{**d,"acoes":[catalog[a] for a in path]},False)
 if native.get("estado_publicacao")!="candidato" or native["passos"]!=path or native["custo_total"]!=cost or set(native["estado_final"])!=state:raise ValueError("Native replay mismatch")
 # All eight descriptors are objective measurements from exact symbolic replay, not aesthetics.
 x=[1,1,1-cost/7,1-len(path)/7,1,1,1,1]
 return {"path":path,"cost":cost,"state":sorted(state),"native_receipt":digest(native),"x":x,"y":1}
def plan(s):
 d=data(s);facts=["entrada","lido","limpo","validado","feito"];acts=[]
 for a in d["acoes"]:
  acts.append({"id":a["nome"],"role":a["nome"],"requires":[[facts.index(a["requer"][0]),1,1],[facts.index(a["acrescenta"][0]),0,0]],"assign":[[facts.index(a["acrescenta"][0]),1]]+([[5,2 if a["nome"]=="normalizar_revisao" else 1]] if a["nome"].startswith("normalizar") else [[6,2 if a["nome"]=="validar_amostra" else 1]] if a["nome"].startswith("validar") else []),"delta":[]})
 q={"version":3,"goal":"plan","id":"receitas-"+uuid.uuid4().hex[:12],"context":{"domain":"software_analysis","initial":[1,0,0,0,0,0,0],"limits":[1]*5+[2,2],"target":[[4,1,1]],"actions":acts,"horizon":4},"constraints":{"budget":500,"alternatives":8}}
 root=run(ROOT/"bridge-r24.cjs",{"action":"request","request":q,"memory":{}})
 r=root["result"]
 if not root.get("ok") or r["version"]!=3 or not 0<=r["used"]<=500:raise ValueError("planner receipt")
 out=[]
 for a in r["alternatives"]:
  try:
   v=validate(s,a["path"])
   if [int(f in v["state"]) for f in facts]+[2 if "normalizar_revisao" in v["path"] else 1,2 if "validar_amostra" in v["path"] else 1]!=a["state"] or a["roles"]!=a["path"]:continue
   out.append(v)
  except ValueError:continue
 return out,r["used"]
def execute(project,request,base):
 if not isinstance(project,str) or not 1<=len(project.strip())<=100 or set(request)!={"mode","scenario","n"} or request["mode"]!="software_plan" or type(request["n"]) is not int or not 1<=request["n"]<=3:raise ValueError("Restricted software plan only")
 s=request["scenario"];d=data(s);n=request["n"]
 k=digest(project.strip());folder=Path(base)/"cain_r24"/"receitas"/k
 native=processar("planejar",d,False);known=validate(s,native["passos"])
 rows=[{"source":"known native",**known}];used=0
 if n>1:
  alternatives,used=plan(s)
  seen={tuple(known["path"])}
  for a in alternatives:
   if tuple(a["path"]) in seen:continue
   seen.add(tuple(a["path"]));rows.append({"source":"CAIN R24",**a})
   if len(rows)>=n:break
 if len(rows)<n:raise ValueError("CAIN no verified alternatives")
 report={"status":"candidato_verificado","automatic_promotion":False,"native_graph_changed":False,"engine":"CAIN R24 typed software planning" if n>1 else "native planner","scenario":s,"plans":rows,"known_cost":known["cost"],"r24_used":used,"simulation_only":True,"training":False}
 if n==1:return report
 statefile=folder/"model-ledger.json";old=json.loads(statefile.read_text(encoding="utf8")) if statefile.exists() else {"examples":[],"snapshot":None}
 knownkeys={e["key"] for e in old["examples"]};items=list(old["examples"]);cycle=max((e["cycle"] for e in items),default=-1)+1
 for row in rows[1:]:
  key=digest([s,row["path"]])
  if key not in knownkeys:items.append({"key":key,"scenario":s,"path":row["path"],"cycle":cycle})
 evidence=[]
 for e in items:
  v=validate(e["scenario"],e["path"])
  if e["key"]!=digest([e["scenario"],e["path"]]):raise ValueError("Ledger integrity")
  evidence.append({**e,"x":v["x"],"y":v["y"]})
 result=run(ROOT.parent/"receitas_neural.cjs",{"project":k,"saved":old["snapshot"],"evidence":evidence})
 write(statefile,{"examples":items,"snapshot":result["snapshot"]})
 report["neural"]={k:v for k,v in result.items() if k!="snapshot"}
 return report
def example():return {"mode":"software_plan","scenario":"analisar_tabela","n":3}
