"""Run with python live_revision.py. Uses local Ollama and isolated SQLite."""
import json, tempfile, unittest, re
from unittest.mock import patch
from copy import deepcopy
import engine
from app import app, TOKEN

NOTE="اختصر المنشور العربي إلى جملتين واضحتين، مع الحفاظ على الغلاف الأزرق و80 صفحة مسطرة ودعوة للمراسلة، دون إضافة أي حقائق."
OLD="ماذا تكتب في أول صفحة من دفتر المحاضرات؟ 📘 دفتر ورق الفجر بغلاف أزرق و80 صفحة مسطّرة. راسلنا للتفاصيل. #ورق_الفجر #طلاب_الجامعة"

class Live(unittest.TestCase):
    def test_real_revision(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(engine,"DB",tmp+"/live.db"):
            with open("revision_fixture.json",encoding="utf8") as fixture:
                original=json.load(fixture)
            self.assertEqual(original["copy"]["ar"]["caption"],OLD)
            engine.save("test",1,original)
            received=[]
            sent=[]
            real_load=json.load
            def observe(response,*args,**kwargs):
                data=real_load(response,*args,**kwargs)
                if isinstance(data,dict) and "response" in data:
                    received.append(json.loads(data["response"]))
                return data
            real_open=engine.urllib.request.urlopen
            def forward(req,**kwargs):
                sent.append(json.loads(req.data)["prompt"])
                return real_open(req,**kwargs)
            with patch("json.load",observe),patch("urllib.request.urlopen",forward):
                r=app.test_client().post("/campaign/test/revise",headers={"X-Studio":TOKEN},json=dict(version=2,note=NOTE))
            with engine.closing(engine.connection()) as db:
                print([dict(row) for row in db.execute("select * from calls")])
                print(received,flush=True)
                self.assertEqual(r.status_code,200,r.data)
                row=db.execute("select * from versions where v=3").fetchone()
                saved=json.loads(row["body"])
            self.assertIn(NOTE,sent[0])
            self.assertIn(OLD,sent[0])
            self.assertEqual(saved["note"],NOTE)
            caption=saved["copy"]["ar"]["caption"]
            self.assertEqual(caption,received[-2]["caption"])
            self.assertEqual(saved["review"],received[-1])
            expected=deepcopy(original["copy"])
            expected["ar"]["caption"]=caption
            self.assertEqual(saved["copy"],expected)
            self.assertFalse(row["approved"])
            self.assertLess(len(caption),len(OLD))
            self.assertEqual(len([s for s in re.split("[.!؟?]+",caption.split("#")[0]) if s.strip()]),2)
            plain=re.sub("[ً-ْ]","",caption)
            self.assertRegex(plain,"غلاف.{0,6}أزرق")
            self.assertRegex(plain,"80 صفحة مسطرة")
            self.assertRegex(plain,"راسلنا|مراسلة")
            self.assertEqual(re.findall(r"\d+",plain),["80"])

if __name__=="__main__":
    unittest.main()
