"""Render a workflow topology screenshot from the exact importable JSON.
This is a custom workflow documentation viewer, not a screenshot of the n8n editor.
"""
import html
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sections=[]
for path in sorted((ROOT/"workflows").glob("*.json")):
    w=json.loads(path.read_text())
    sections.append("<article><h2>"+html.escape(w['name'])+"</h2><p>"+html.escape(path.name)+"</p><div class='flow'>")
    for node in w["nodes"]:
        sections.append("<div class='node'><small>"+html.escape(node['type'].split('.')[-1])+"</small><strong>"+html.escape(node['name'])+"</strong></div>")
        for outputs in w["connections"].get(node["name"],{}).get("main",[]):
            for target in outputs:
                sections.append("<span class='arrow' title='"+html.escape(target['node'])+"'>→</span>")
    sections.append("</div></article>")
page_html = """<!doctype html><meta charset="utf-8"><style>
body{background:#101b2c;color:#e8effb;font:16px system-ui;margin:0;padding:40px}
h1{font-size:36px;margin:6px 0} p,small{color:#93b2cd}article{background:#1b2b41;border:1px solid #435774;border-radius:12px;padding:17px 24px;margin:18px 0}
h2{font-size:20px;margin:0}.flow{display:flex;align-items:center;gap:16px}.node{flex:1;background:#243b52;border:1px solid #60879d;padding:18px;border-radius:10px;display:grid;gap:8px}.arrow{color:#70e1c0;font-size:36px}header{color:#6be0c9;letter-spacing:2px}
</style><header>SUPPORTOPS / WORKFLOW CATALOG</header><h1>Importable workflow topology</h1><p>Rendered from the exact repository JSON • custom documentation viewer, not the n8n editor</p>"""+''.join(sections)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
    page=browser.new_page(viewport={"width":1140,"height":920},device_scale_factor=1)
    page.set_content(page_html)
    page.screenshot(path=str(ROOT/"docs"/"workflow-topology.png"),full_page=True)
    browser.close()
