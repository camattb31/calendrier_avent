"""Chromium: no real email, no real data, no network. Simulate the parent bridge."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
source=(root/'club.html').read_text()
stub="""<script>Object.defineProperty(window,'localStorage',{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)}}});window.testCalls=[];window.testFail=false;window.addEventListener('message',e=>{if(e.data?.type==='nd-rpc'){testCalls.push(e.data);let data=e.data.action==='get'?{revision:0,state:{}}:e.data.action==='invite'?{accepted:true}:{success:true,revision:1};window.dispatchEvent(new MessageEvent('message',{source:window,origin:location.origin,data:{type:'nd-rpc-result',id:e.data.id,data,error:testFail&&e.data.action==='invite'?'Simulation : service indisponible':null}}))}});</script>"""
# about:blank has an opaque origin; replace postMessage only in this simulated bridge.
source=source.replace("parent.postMessage({type:'nd-rpc',id,action,...extra},location.origin)","window.dispatchEvent(new MessageEvent('message',{data:{type:'nd-rpc',id,action,...extra}}))").replace("parent.postMessage({type:'nd-save-status',pending:true},location.origin)","void 0").replace("parent.postMessage({type:'nd-save-status',pending:ndPending>0},location.origin)","void 0")
i=source.index('<script');source=source[:i]+stub+source[i:]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page();page.route('**/*',lambda r:r.abort());page.set_default_timeout(5000);page.on('dialog',lambda d:d.accept());errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(source,wait_until='domcontentloaded');page.get_by_role('button',name='Soirées',exact=True).click();assert page.get_by_role('button',name='Envoyer directement').count()==0
 page.close();page=b.new_page();page.route('**/*',lambda r:r.abort());page.set_default_timeout(5000);page.on('dialog',lambda d:d.accept());page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(source.replace("const live=new URLSearchParams(location.search).get('live')==='1'&&parent!==window;","const live=true;"),wait_until='domcontentloaded')
 page.get_by_role('button',name='Soirées',exact=True).click();page.get_by_role('button',name='Envoyer directement').click();page.wait_for_function("state.evenings.length===1 && ndPending===0");assert page.evaluate("testCalls.filter(x=>x.action==='invite').length") == 1
 page.get_by_role('button',name='Envoyer directement').click();page.wait_for_function("testCalls.filter(x=>x.action==='invite').length===2");assert page.evaluate('state.evenings.length')==1
 page.evaluate('testFail=true');page.get_by_role('button',name='Envoyer directement').click();page.wait_for_function("testCalls.filter(x=>x.action==='invite').length===3");assert page.evaluate('state.evenings.length')==1
 assert not errors,errors
 print('PASS: invitation directe cachée en aperçu, pont RPC, historique sans doublon et erreur simulée')
 b.close()
