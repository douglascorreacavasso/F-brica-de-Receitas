import json, os, sys, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
_TMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ.setdefault('FABRICA_DADOS', _TMP.name)
import app
from uso_do_grafo import UsoDoGrafo


class GrafoTest(unittest.TestCase):
    def test_api_ensina_reabre_sugere_e_exporta(self):
        with tempfile.TemporaryDirectory() as d:
            antes = app.USO
            app.USO = UsoDoGrafo(Path(d) / 'g.sqlite', 'Fábrica de Receitas')
            s = ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
            threading.Thread(target=s.serve_forever, daemon=True).start()

            def api(rota, corpo=None):
                r = urllib.request.Request(f'http://127.0.0.1:{s.server_port}{rota}', None if corpo is None else json.dumps(corpo).encode(), {'X-Fabrica-Token': app.TOKEN})
                try: return json.load(urllib.request.urlopen(r))
                except urllib.error.HTTPError as e: return json.load(e)
            try:
                bom = {'inicio': ['a'], 'objetivo': ['b'], 'acoes': [{'nome': 'segredo', 'requer': ['a'], 'acrescenta': ['b']}]}
                self.assertEqual(api('/api/planejar', bom)['passos'], ['segredo'])
                self.assertEqual(api('/api/planejar', dict(bom, objetivo=['z']))['estado'], 'sem_plano_no_orcamento')
                self.assertIn('erro', api('/api/grafo', {}))
                r = api('/api/aprendizado')
                self.assertEqual([(e['x']['acao'], e['y']) for e in r['eventos']], [('planejar', True), ('planejar', False), ('grafo', False)])
                self.assertEqual({'project','task','schema_id','x','y','event_id','source'}-set(r['eventos'][0]), set())
                self.assertNotIn('segredo', json.dumps(r))
                self.assertEqual(app.USO.sugerir('inicio')[0]['acao'], 'planejar')
            finally:
                s.shutdown(); s.server_close(); app.USO = antes


if __name__ == '__main__': unittest.main()
