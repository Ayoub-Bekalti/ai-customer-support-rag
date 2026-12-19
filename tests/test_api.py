import os,tempfile,unittest,json
from unittest.mock import patch
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ.setdefault("SQLITE_PATH",str(Path(tmp.name)/"test.db"))
os.environ.setdefault("SUPPORT_TOKEN","synthetic-test-token-not-for-production")
from fastapi.testclient import TestClient
from app.main import app,embedding,chunk_text
HEADER={"Authorization":"Bearer "+os.environ["SUPPORT_TOKEN"]}
class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(app).__enter__()
    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)
    def post(self,path,data):
        r=self.client.post(path,json=data,headers=HEADER)
        self.assertEqual(r.status_code,200,r.text)
        return r.json()
    def test_auth(self):
        self.assertEqual(self.client.get("/v1/metrics").status_code,401)
        self.assertEqual(self.client.get("/health").status_code,200)
    def test_ingest_and_ticket(self):
        self.post("/v1/documents",{"source":"test-shipping","text":"Shipment tracking: select Orders in the customer portal and open the tracking link."})
        payload={"id":"test-ticket","conversation_id":"alpha","message":"How does shipment tracking work?"}
        r=self.post("/v1/tickets",payload)
        self.assertEqual(r["status"],"drafted")
        self.assertTrue(r["citations"])
        self.assertEqual(r,self.post("/v1/tickets",payload))
        self.assertEqual(self.client.post("/v1/tickets",json={**payload,"message":"other"},headers=HEADER).status_code,409)
        hist=self.client.get("/v1/history/alpha",headers=HEADER).json()
        self.assertEqual(len(hist),1)
    def test_routing(self):
        for i,message in enumerate(["Unacceptable delivery!","I need a lawyer","zqxwplm jjjkkkl"]):
            result=self.post("/v1/tickets",{"id":"risk"+str(i),"conversation_id":"beta","message":message})
            self.assertEqual(result["status"],"escalated")
            self.assertEqual(result["citations"],[])
        self.post("/v1/tickets/risk0/resolve",{"answer":"Human follow-up"})
        queue=self.client.get("/v1/escalations",headers=HEADER).json()
        self.assertNotIn("risk0",[r["id"] for r in queue])
    def test_ingestion_and_model_failure(self):
        self.assertIn('shipping.txt',self.post('/v1/ingest-directory',{})['documents'])
        with patch('app.main.model_select',side_effect=TimeoutError):
            r=self.post('/v1/tickets',{'id':'model-error','conversation_id':'gamma','message':'How does shipment tracking work?'})
        self.assertEqual(r['status'],'escalated')
        self.assertFalse(r['citations'])
    def test_imap_mock(self):
        from unittest.mock import MagicMock
        mail=MagicMock()
        mail.__enter__.return_value=mail
        mail.uid.side_effect=[("OK",[b"123"]),("OK",[(b"header",b"From: test@example.invalid\r\nSubject: Shipment tracking\r\nMessage-ID: <test-123@example.invalid>\r\nContent-Type: text/plain\r\n\r\nHow can I track my shipment?")]),("OK",[b"stored"])]
        with patch.dict(os.environ, {"IMAP_HOST":"imap.example.invalid","IMAP_USER":"synthetic@example.invalid","IMAP_PASSWORD":"not-real"}):
            with patch("app.main.imaplib.IMAP4_SSL",return_value=mail):
                self.assertEqual(self.post("/v1/email/poll",{})["processed"],1)
        self.assertIn("store", [c.args[0] for c in mail.uid.call_args_list])
    def test_events(self):
        self.post("/v1/events",{"id":"failure","detail":"Workflow execution failed"})
        self.post("/v1/events",{"id":"failure","detail":"Workflow execution failed"})
        self.assertEqual(self.client.get("/v1/metrics",headers=HEADER).json()["workflow_errors"],1)
    def test_vectors(self):
        v=embedding("a parcel tracking")
        self.assertAlmostEqual(sum(x*x for x in v),1)
        self.assertEqual(v,embedding("a parcel tracking"))
        self.assertEqual(len(chunk_text("a\n\nb")),2)
    def test_workflows(self):
        for p in (Path(__file__).resolve().parents[1]/"workflows").glob("*.json"):
            w=json.loads(p.read_text())
            names={n["name"] for n in w["nodes"]}
            for name, outputs in w["connections"].items():
                self.assertIn(name,names)
                for branch in outputs["main"]:
                    for edge in branch:self.assertIn(edge["node"],names)
            self.assertFalse(w["active"])
if __name__=="__main__":unittest.main()
