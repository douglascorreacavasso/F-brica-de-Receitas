import os,sys,tempfile,json,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import creative_r24 as c
class R24Recipe(unittest.TestCase):
 def test_actual_and_restore(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);q=c.execute("qa",{**c.example(),"n":1},p);self.assertEqual(q["known_cost"],4);self.assertFalse((p/"cain_r24").exists())
   r=c.execute("qa",c.example(),p);self.assertEqual(len(r["plans"]),3);self.assertEqual(len({tuple(a["path"]) for a in r["plans"]}),3)
   self.assertEqual(r["neural"]["samples"],2);self.assertEqual(r["neural"]["score"]["status"],"cold_start");self.assertEqual(r["neural"]["graph"]["eventos"],8);self.assertFalse(r["training"])
   self.assertEqual(c.execute("qa",c.example(),p)["neural"]["samples"],2)
   s=c.execute("other",c.example(),p);self.assertEqual(s["neural"]["samples"],2)
   path=p/"cain_r24"/"receitas"/c.digest("qa")/"model-ledger.json";other=p/"cain_r24"/"receitas"/c.digest("other")/"model-ledger.json"
   x=json.loads(path.read_text(encoding="utf8"));y=json.loads(other.read_text(encoding="utf8"))
   self.assertNotEqual(x["snapshot"]["schema"],y["snapshot"]["schema"]);self.assertEqual(x["snapshot"]["initial_sha"],y["snapshot"]["initial_sha"])
   x["snapshot"]["sha"]="0"*64;path.write_text(json.dumps(x),encoding="utf8")
   with self.assertRaises(ValueError):c.execute("qa",c.example(),p)
 def test_negative(self):
  with tempfile.TemporaryDirectory() as t:
   with self.assertRaises(ValueError):c.execute("qa",{**c.example(),"scenario":"unknown"},Path(t))
   with self.assertRaises(ValueError):c.execute("qa",{**c.example(),"execute":True},Path(t))
   with self.assertRaises(ValueError):c.validate("analisar_tabela",["resumir"])
   with self.assertRaises(ValueError):c.validate("analisar_tabela",["ler","ler"])
if __name__=="__main__":unittest.main()
