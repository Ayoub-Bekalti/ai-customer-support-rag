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
# The isolated runner's UID may differ from the image's node UID.
# Only synthetic CI credentials are present; the directory is deleted at exit.
chmod 755 "$TMP_DIR"
chmod 644 "$TMP_DIR/credentials.json" "$TMP_DIR/workflow.json"
# Migrate and import while no n8n server process holds the SQLite volume.
docker compose run --rm --no-deps -T --entrypoint n8n n8n import:workflow --separate --input=/workflows
# n8n 3.x initializes its active encryption key during normal server startup,
# not during workflow import. Initialize once, then stop before CLI mutations.
docker compose up -d --no-deps --wait --wait-timeout 300 n8n
docker compose stop -t 30 n8n
docker compose run --rm --no-deps -T -v "$TMP_DIR:/ci:ro" --entrypoint n8n n8n import:credentials --input=/ci/credentials.json
docker compose run --rm --no-deps -T -v "$TMP_DIR:/ci:ro" --entrypoint n8n n8n import:workflow --input=/ci/workflow.json
docker compose run --rm --no-deps -T --entrypoint n8n n8n publish:workflow --id=PortfolioSupport
# Restart the now-initialized server after all database mutations are complete.
docker compose up -d --no-deps --wait --wait-timeout 300 n8n
curl --fail-with-body --max-time 30 -H "X-Webhook-Key: $TEST_WEBHOOK_KEY" -H 'Content-Type: application/json' --data "@$TMP_DIR/ticket.json" http://localhost:5678/webhook/support-ci-test > "$TMP_DIR/response.json"
python3 - "$TMP_DIR/response.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]));assert r['status']=='drafted' and r['citations'] and r['category']=='shipping',r
print('Native n8n webhook returned grounded shipping answer with citations')
PY
