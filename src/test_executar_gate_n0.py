import os, json, sqlite3, tempfile, unittest, shutil
from pathlib import Path
from executar_gate_n0 import execute,verify,rollback,plano,MOTRIZ_FILES,MEDICAO_NS
MOTRIZ=os.environ.get("MOTRIZ_FONTE_PINADA")
class TesteGate(unittest.TestCase):
    def setUp(self):
        if not MOTRIZ:self.skipTest("defina MOTRIZ_FONTE_PINADA para checkout público pinado e revisado")
        self.t=tempfile.TemporaryDirectory()
        self.w=Path(self.t.name)/"isolado"
    def tearDown(self):
        if hasattr(self,"t"):self.t.cleanup()
    def rows(self):
        db=self.w/"dados"/"motriz.db"
        with sqlite3.connect(db) as c:return tuple(c.execute("SELECT COUNT(*) FROM "+t).fetchone()[0] for t in ("motores","versoes","provas","nos","arestas"))
    def test_plano(self):
        self.assertEqual((len(plano(True)["passos"]),plano(True)["custo_total"]),(8,15))
        self.assertEqual((len(plano(False)["passos"]),plano(False)["custo_total"]),(9,19))
        self.assertEqual(plano(True)["estado"],"simulada_nao_executada")
    def test_execucao_real_e_verificacao(self):
        r=execute(self.w,MOTRIZ);self.assertEqual(r["status"],"executada_candidata")
        self.assertEqual(len(r["recibo"]["etapas"]),8)
        self.assertEqual(verify(self.w,MOTRIZ),r["recibo"])
        self.assertEqual([x["n"] for x in r["recibo"]["medicoes"]],MEDICAO_NS)
        self.assertEqual(self.rows(),(1,1,1,2,1))
    def test_idempotencia(self):
        r=execute(self.w,MOTRIZ);rows=self.rows()
        s=execute(self.w,MOTRIZ);self.assertEqual(s["status"],"idempotente");self.assertEqual(s["recibo"],r["recibo"]);self.assertEqual(rows,self.rows())
    def test_falhas_antes_de_registrar(self):
        for etapa in (1,2,3,4,5,6,7,8,9):
            with self.subTest(etapa=etapa):
                with self.assertRaisesRegex(RuntimeError,"falha injetada"):execute(self.w,MOTRIZ,etapa)
                self.assertEqual(self.rows(),(0,0,0,0,0))
                self.assertFalse(list(self.w.glob(".stage-*")))
                self.assertFalse(list(self.w.glob("motores/*/*/motor.py")))
        self.assertEqual(execute(self.w,MOTRIZ)["status"],"executada_candidata")
    def test_rollback_preserva_recibo_e_nao_ativa(self):
        r=execute(self.w,MOTRIZ);before=self.rows()
        record=rollback(self.w,MOTRIZ);self.assertEqual(record,r["recibo"]);self.assertEqual(self.rows(),before)
        self.assertEqual(verify(self.w,MOTRIZ),r["recibo"])
        self.assertEqual(execute(self.w,MOTRIZ)["status"],"revertida")
        self.assertFalse(list(self.w.glob("motores/*/*/motor.py")));self.assertTrue(list(self.w.glob("rollback/*/*/motor.py")))
        with sqlite3.connect(self.w/"dados"/"motriz.db") as db:self.assertEqual(db.execute("SELECT versao_ativa FROM motores").fetchone()[0],None)
    def test_adulteracao_recusada(self):
        execute(self.w,MOTRIZ);p=next(self.w.glob("motores/*/*/motor.py"));p.write_text("# adulterado")
        with self.assertRaisesRegex(ValueError,"adulterado"):verify(self.w,MOTRIZ)
        with self.assertRaises(ValueError):execute(self.w,MOTRIZ)
    def test_verificador_nao_cria_ausente(self):
        self.assertRaises(ValueError,verify,self.w,MOTRIZ)
        self.assertFalse(self.w.exists())
    def test_caminho_catalogo_adulterado(self):
        execute(self.w,MOTRIZ)
        with sqlite3.connect(self.w/"dados"/"motriz.db") as c:c.execute("UPDATE versoes SET pasta=?",(str(Path(self.t.name)/"fora"),))
        self.assertRaises(ValueError,verify,self.w,MOTRIZ)
        self.assertRaises(ValueError,rollback,self.w,MOTRIZ)
    def test_pasta_nao_vazia_recusada(self):
        self.w.mkdir();(self.w/"nao_tocar.txt").write_text("intacto")
        with self.assertRaisesRegex(ValueError,"pasta nova"):execute(self.w,MOTRIZ)
        self.assertEqual((self.w/"nao_tocar.txt").read_text(),"intacto")
    def test_motriz_pin_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            fake=Path(d);shutil.copytree(Path(MOTRIZ)/"motriz",fake/"motriz")
            p=fake/"motriz"/"provas.py";p.write_bytes(p.read_bytes()+b"\n# tamper")
            with self.assertRaisesRegex(ValueError,"não corresponde ao pin"):execute(self.w,fake)
            self.assertFalse((self.w/"dados"/"motriz.db").exists())
if __name__=="__main__":unittest.main()
