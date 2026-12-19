"""Exercise the actual HTTP service with a seeded evidence document."""
import json,os,urllib.request
BASE=os.getenv("BASE_URL","http://127.0.0.1:8000")
TOKEN=os.environ["SUPPORT_TOKEN"]
def call(path,body=None):
    req=urllib.request.Request(BASE+path,None if body is None else json.dumps(body).encode(),{"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as res:return json.load(res)
assert call("/health")["ok"]
assert call("/v1/ingest-directory",{})["documents"]
ticket=call("/v1/tickets",{"id":"smoke-001","conversation_id":"smoke","message":"How does shipment tracking work?"})
assert ticket["status"]=="drafted" and ticket["citations"],ticket
assert call("/v1/tickets",{"id":"smoke-001","conversation_id":"smoke","message":"How does shipment tracking work?"})==ticket
risk=call("/v1/tickets",{"id":"smoke-002","conversation_id":"smoke","message":"I am furious and want a manager."})
assert risk["status"]=="escalated",risk
assert call("/v1/metrics")["tickets"]>=2
print(json.dumps(ticket,indent=2))
