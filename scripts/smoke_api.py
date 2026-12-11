"""Smoke all 12 modes using the actual example data from local UI (Node needed)."""
import argparse, json, os, pathlib, re, subprocess, sys, tempfile, time, urllib.request, urllib.error
R=pathlib.Path(__file__).resolve().parent.parent
p=argparse.ArgumentParser();p.add_argument('--exe');args=p.parse_args()
with tempfile.TemporaryDirectory() as tmp:
 env={**os.environ,'FABRICA_DADOS':str(pathlib.Path(tmp)/'dados')}
 command=[args.exe] if args.exe else [sys.executable,str(R/'src/app.py')]
 proc=subprocess.Popen(command+['--porta','0','--sem-navegador'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  line=proc.stdout.readline().strip();assert line.startswith('http://127.0.0.1:'),line
  def req(path,data=None,token=None):
   h={'Content-Type':'application/json'}
   if token:h['X-Fabrica-Token']=token
   return urllib.request.urlopen(urllib.request.Request(line.rstrip('/')+path,data=None if data is None else json.dumps(data).encode(),headers=h),timeout=30)
  html=req('/').read().decode();assert req('/index.html').status==200;assert req('/icone.svg').status==200
  token=re.search(r"token='([^']+)'",html).group(1)
  raw=html.split('const exemplos=',1)[1].split(';function exemplo()',1)[0]
  examples=json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify('+raw+'))'],text=True))
  assert len(examples)==12
  results={}
  for mode,d in examples.items():
   with req('/api/'+mode,d,token) as r:
    result=json.load(r);assert r.status==200 and 'erro' not in result;results[mode]=result.get('estado_publicacao',result.get('estado'))
  try:req('/api/sintetizar',examples['sintetizar']);raise AssertionError('unauthorized accepted')
  except urllib.error.HTTPError as e:assert e.code==403
  cat=json.load(req('/api/catalogo',token=token));assert len(cat)==12,len(cat)
  print(json.dumps({'rotas':results,'catalogo':len(cat),'icone':True,'index_local':True,'sem_token':403},ensure_ascii=False))
 finally:
  proc.terminate();proc.wait(timeout=15)
