"""Generate version-controlled n8n JSON; no secrets are present."""
import json,uuid
from pathlib import Path
out=Path(__file__).resolve().parents[1]/"workflows"
def node(name,kind,v,pos,params,**extra):
    return {"id":str(uuid.uuid5(uuid.NAMESPACE_URL,"supportops:"+name)), "name":name,"type":"n8n-nodes-base."+kind,"typeVersion":v,"position":pos,"parameters":params,**extra}
def request(name,path,body=None):
    params={"method":"POST","url":"http://api:8000"+path,"authentication":"genericCredentialType","genericAuthType":"httpHeaderAuth","options":{"timeout":60000}}
    if body is not None: params.update(sendBody=True,specifyBody="json",jsonBody=body)
    return node(name,"httpRequest",4.2,[600,200],params,retryOnFail=True,maxTries=3,waitBetweenTries=2500)
def workflow(filename,name,nodes):
    connections={a["name"]:{"main":[[{"node":b["name"],"type":"main","index":0}]]} for a,b in zip(nodes,nodes[1:])}
    (out/filename).write_text(json.dumps({"name":name,"nodes":nodes,"connections":connections,"settings":{"executionOrder":"v1"},"active":False,"pinData":{}},indent=2)+"\n")
web=node("Authenticated ticket webhook","webhook",2,[300,200],{"httpMethod":"POST","path":"support-ticket","authentication":"headerAuth","responseMode":"lastNode","options":{}},webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL,"supportops:ticket-webhook")))
workflow("01-ticket-intake.json","SupportOps | Ticket Intake",[web,request("Classify, retrieve and route","/v1/tickets","={{ JSON.stringify($json.body) }}")])
def timer(name,minutes):
    return node(name,"scheduleTrigger",1.2,[300,200],{"rule":{"interval":[{"field":"minutes","minutesInterval":minutes}]}})
workflow("02-document-ingestion.json","SupportOps | Knowledge Sync",[timer("Every fifteen minutes",15),request("Index approved documents","/v1/ingest-directory","{}")])
workflow("03-email-intake.json","SupportOps | IMAP Intake",[timer("Every five minutes",5),request("Poll protected mailbox","/v1/email/poll","{}")])
err=node("Workflow error","errorTrigger",1,[300,200],{})
workflow("04-error-monitor.json","SupportOps | Error Monitor",[err,request("Record sanitized failure","/v1/events",'={{ JSON.stringify({id: String($json.execution?.id || $execution.id), detail: "Workflow execution failed"}) }}')])
