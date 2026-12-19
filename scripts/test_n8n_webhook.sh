#!/usr/bin/env bash
# Disposable Compose integration test; never run against a production n8n instance.
set -euo pipefail
: "${SUPPORT_TOKEN:?Expected CI API token}"
: "${CI:?This script is for a disposable CI instance}"
TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT
export TMP_DIR
export TEST_WEBHOOK_KEY=$(python3 -c 'import secrets;print(secrets.token_hex(24))')
python3 - <<'PY'
import json,os,pathlib
root=pathlib.Path(os.environ['TMP_DIR'])
creds=[{'id':'PortfolioTestIn1','name':'CI inbound header','type':'httpHeaderAuth','data':{'name':'X-Webhook-Key','value':os.environ['TEST_WEBHOOK_KEY']}},{'id':'PortfolioTestApi','name':'CI support API header','type':'httpHeaderAuth','data':{'name':'Authorization','value':'Bearer '+os.environ['SUPPORT_TOKEN']}}]
(root/'credentials.json').write_text(json.dumps(creds))
w=json.loads(pathlib.Path('workflows/01-ticket-intake.json').read_text());w['id']='PortfolioSupport';w['name']='Support CI integration';w['nodes'][0]['credentials']={'httpHeaderAuth':{'id':creds[0]['id'],'name':creds[0]['name']}};w['nodes'][0]['parameters']['path']='support-ci-test';w['nodes'][0]['webhookId']='e287ceaa-80a3-4f41-9c88-1999b9e85801';w['nodes'][1]['credentials']={'httpHeaderAuth':{'id':creds[1]['id'],'name':creds[1]['name']}};(root/'workflow.json').write_text(json.dumps(w))
ticket=json.loads(pathlib.Path('data/sample-ticket.json').read_text());ticket['id']='ci-webhook-001';(root/'ticket.json').write_text(json.dumps(ticket))
PY
docker compose cp "$TMP_DIR/credentials.json" n8n:/tmp/ci-credentials.json
docker compose cp "$TMP_DIR/workflow.json" n8n:/tmp/ci-workflow.json
docker compose exec -T n8n n8n import:credentials --input=/tmp/ci-credentials.json
docker compose exec -T n8n rm -f /tmp/ci-credentials.json
docker compose exec -T n8n n8n import:workflow --input=/tmp/ci-workflow.json
docker compose exec -T n8n n8n publish:workflow --id=PortfolioSupport
docker compose restart n8n
for i in $(seq 1 50); do if curl -fsS http://localhost:5678/ >/dev/null 2>&1; then break; fi; sleep 2; done
curl --fail-with-body --max-time 30 -H "X-Webhook-Key: $TEST_WEBHOOK_KEY" -H 'Content-Type: application/json' --data "@$TMP_DIR/ticket.json" http://localhost:5678/webhook/support-ci-test > "$TMP_DIR/response.json"
python3 - "$TMP_DIR/response.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]));assert r['status']=='drafted' and r['citations'] and r['category']=='shipping',r
print('Native n8n webhook returned grounded shipping answer with citations')
PY
