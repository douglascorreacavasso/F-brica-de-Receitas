"""Auditoria de arquivos da distribuição; não executa binários de outra plataforma."""
import base64,hashlib,io,json,re,struct,tarfile,zipfile,subprocess,sys
from pathlib import Path
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
N=['FabricaReceitas-Setup-Windows-x64.exe','FabricaReceitas-Setup-Linux.sh','FabricaReceitas-Setup-macOS.zip']
def sha(b):return hashlib.sha256(b).hexdigest()
for line in (R/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 h,n=line.split();assert n in N and sha((R/n).read_bytes())==h
assert len((R/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines())==3
required=['index.html','index.en.html','index.js','README.en.md','documentos/MANUAL.md','RELEASE_HOLD.md','README.md','INSTALL.md','AUTHORS.md','NOTICE.md','SECURITY.md','CHANGELOG.md','CONTRIBUTING.md','VERSION','.gitignore','.nojekyll','.github/workflows/distribuicao.yml','VERIFICAR_WINDOWS.bat','VERIFICAR_LINUX.sh','VERIFICAR_MACOS.command']
assert all((R/f).is_file() for f in required)
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('href','src') and v and not v.startswith(('#','mailto:','http:','https:')):self.links.append(v)
p=Links()
for page in ('index.html','index.en.html'):
 p.feed((R/page).read_text(encoding='utf-8'))
assert all((R/link.split('#')[0]).is_file() for link in p.links)
assert not (set(N)&set(p.links)), 'Instalador legado exposto durante bloqueio'
exe=(R/N[0]).read_bytes();assert exe[:2]==b'MZ';pe=struct.unpack_from('<I',exe,60)[0];assert exe[pe:pe+4]==b'PE\0\0';assert struct.unpack_from('<H',exe,pe+4)[0]==0x8664;assert struct.unpack_from('<H',exe,pe+24)[0]==0x20b;assert struct.unpack_from('<H',exe,pe+24+68)[0]==2;assert b'.rsrc\0\0\0' in exe;assert (R/'assets/icone.png').read_bytes() in exe
# Locate the embedded archive directly in the PE, even on a Git checkout that
# omits the generated payload.zip. The end-of-central-directory record fixes its start.
embedded=None
for match in re.finditer(b'PK\x05\x06',exe):
 pos=match.start()
 if pos+22>len(exe):continue
 try:
  _,disk,cd_disk,on_disk,total,cd_size,cd_offset,comment=struct.unpack_from('<4s4H2IH',exe,pos)
  start=pos-cd_size-cd_offset;end=pos+22+comment
  if disk or cd_disk or on_disk!=total or start<0 or end>len(exe) or exe[start:start+4]!=b'PK\x03\x04':continue
  candidate=exe[start:end]
  with zipfile.ZipFile(io.BytesIO(candidate)) as z:
   if 'src/desktop.py' in z.namelist():embedded=candidate;break
 except (struct.error,zipfile.BadZipFile,ValueError):continue
assert embedded is not None,'Payload Windows não encontrado'
with zipfile.ZipFile(io.BytesIO(embedded)) as z:
 assert z.testzip() is None
 for n in z.namelist():assert not n.startswith('/') and '..' not in Path(n).parts
 assert 'src/desktop.py' in z.namelist() # binário histórico: não equivale à fonte atual
with zipfile.ZipFile(R/N[2]) as z:
 assert z.testzip() is None
 f=z.getinfo('Instalar Fabrica de Receitas.command');assert (f.external_attr>>16)&0o111;mac=z.read(f)
for data,target in [((R/N[1]).read_bytes(),'Linux'),(mac,'Darwin')]:
 header,encoded=data.split(b'__FABRICA_PAYLOAD__\n',1);blob=base64.b64decode(encoded,validate=False);assert sha(blob).encode() in header;assert ('"'+target+'"').encode() in header
 with tarfile.open(fileobj=io.BytesIO(blob)) as t:
  for m in t.getmembers():
   assert not m.name.startswith('/') and '..' not in Path(m.name).parts and m.isfile()
   if m.name.startswith('src/'):assert t.extractfile(m) is not None
  if target=='Darwin':assert t.extractfile('Fabrica.icns').read(4)==b'icns' and 'Info.plist' in t.getnames()
 if sys.platform!='win32':subprocess.run(['sh','-n'],input=data,check=True)
print(json.dumps({'raiz':len(required),'links_locais':len(p.links),'instaladores':3,'hashes':True,'windows_PE32+_GUI_x64_icone_payload':True,'linux_payload_legado':True,'macos_zip_icone_payload_legado':True,'observacao':'Auditoria estrutural de binários legados bloqueados; não comprova equivalência com a fonte atual nem execução nativa.'},ensure_ascii=False,indent=2))
