"""Servidor HTTP exclusivamente local, sem dependências web externas."""
import json,os,secrets,webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from fabrica import sintetizar,planejar,Catalogo
from receitas_v30 import sintetizar_refinado,descobrir
from receitas_v31 import aprender_acoes,condicionais,conformidade,decompor
from receitas_v32 import parametricas,guardas_compostas,grafo_receita,replanejar
from uso_do_grafo import UsoDoGrafo
ROOT=Path(__file__).resolve().parent; TOKEN=secrets.token_urlsafe(32)
DEFAULT_DATA=Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.local'/'share')))/'FabricaDeReceitas'/'dados'
DATA=Path(os.environ.get('FABRICA_DADOS',str(DEFAULT_DATA)));  DATA.mkdir(parents=True,exist_ok=True)
CAT=Catalogo(DATA/'catalogo.sqlite3')
# Aprendizado de uso ao lado do catálogo; o catálogo não muda.
USO=UsoDoGrafo(DATA/'grafo-aprendizado.sqlite','Fábrica de Receitas')
def deu_certo(r): return r.get('estado') not in ('sem_plano_no_orcamento','rejeitado','abstencao') and not r.get('contraexemplos')
class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,mime='application/json; charset=utf-8'):
        if not isinstance(body,bytes): body=json.dumps(body,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"); self.end_headers(); self.wfile.write(body)
    def local(self): return self.headers.get('Host','') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def do_GET(self):
        if not self.local(): return self.send(403,{'erro':'Host inválido'})
        if self.path in ('/','/index.html'): return self.send(200,(ROOT/'index.html').read_text(encoding='utf-8').replace('__TOKEN__',TOKEN).encode(),'text/html; charset=utf-8')
        if self.path=='/icone.svg': return self.send(200,(ROOT/'icone.svg').read_bytes(),'image/svg+xml')
        if self.path=='/api/catalogo' and self.headers.get('X-Fabrica-Token')==TOKEN: return self.send(200,CAT.listar())
        if self.path=='/api/aprendizado' and self.headers.get('X-Fabrica-Token')==TOKEN: return self.send(200,{'sugestoes':USO.sugerir(),'eventos':USO.exportar_mnemos()})
        return self.send(404,{'erro':'Rota não encontrada'})
    def do_POST(self):
        if not self.local() or self.headers.get('X-Fabrica-Token')!=TOKEN: return self.send(403,{'erro':'Solicitação não autorizada'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=2_000_000: return self.send(413,{'erro':'Tamanho inválido'})
            d=json.loads(self.rfile.read(n),parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Número não finito'))); fn={'/api/sintetizar':sintetizar,'/api/planejar':planejar,'/api/refinar':sintetizar_refinado,'/api/descobrir':descobrir,'/api/acoes':aprender_acoes,'/api/condicionais':condicionais,'/api/conformidade':conformidade,'/api/decompor':decompor,'/api/parametricas':parametricas,'/api/guardas_compostas':guardas_compostas,'/api/grafo':grafo_receita,'/api/replanejar':replanejar}.get(self.path)
            if not fn: return self.send(404,{'erro':'Rota não encontrada'})
            try: r=fn(d)
            except Exception: USO.passo(self.path[5:],False); raise
            USO.passo(self.path[5:],deu_certo(r))
            if r.get('estado_publicacao')=='candidato': r['catalogo_id']=CAT.salvar(r)
            return self.send(200,r)
        except (ValueError,TypeError,KeyError,OverflowError) as e: return self.send(400,{'erro':str(e)})
        except Exception: return self.send(500,{'erro':'Erro interno; consulte o terminal'})
def main():
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--porta',type=int,default=0); p.add_argument('--sem-navegador',action='store_true'); args=p.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.porta),Handler) as server:
        url=f'http://127.0.0.1:{server.server_port}/'; print(url,flush=True)
        if not args.sem_navegador: webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass

if __name__=='__main__':
    main()
