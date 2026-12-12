"""Exercise actual gift HTML inside Chromium without any network navigation."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
# isolated storage, no remote writes or real accounts
stub='''<script>Object.defineProperty(window,'localStorage',{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1200,'height':900});page.set_default_timeout(4000);page.on('dialog',lambda d:d.accept());errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort())
 def load(name):
  # fresh blank document per test, no actual URL navigation
  global page
  page.close();page=b.new_page(viewport={'width':1200,'height':900});page.set_default_timeout(4000);page.on('dialog',lambda d:d.accept());page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());s=(root/(name+'.html')).read_text();i=s.index('<script');s=s[:i]+stub+s[i:];page.set_content(s,wait_until='domcontentloaded')
 load('club');page.get_by_role('button',name='Ludothèque',exact=True).click();page.evaluate("go('Unlock! & enquêtes')");page.get_by_text('Catalogue Unlock! · 59 scénarios').click();page.locator('#catalogBox42').select_option('Escape Adventures');page.get_by_role('button',name='Ajouter cette collection').click();assert page.evaluate('state.episodes.length')==3;page.evaluate("document.getElementById('catalogBox42').value='Escape Adventures';importCatalogBox42()");assert page.evaluate('state.episodes.length')==3;assert page.evaluate('state.episodes.every(e=>e.status===\'À jouer\')');print('PASS: Club catalogue, import et dédoublonnage')
 load('travel');page.evaluate("configure([{name:'Ville A',description:'Test',coords:[2.35,48.85],date:'2026-01-03'},{name:'Ville B',description:'Test',coords:[1.44,43.6],date:'2026-03-03'}],true)");page.get_by_role('button',name='Carte détaillée').click();page.get_by_role('link',name='OpenStreetMap contributors').wait_for();page.get_by_role('button',name='Carte hors ligne').click();page.get_by_text('Fond géographique : Natural Earth').wait_for();print('PASS: Travel bascule carte et fond hors ligne (tuiles bloquées volontairement)')
 assert not errors,errors
 b.close()
