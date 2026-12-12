"""Local Chromium test: simulated HTTPS and Supabase, no external traffic or real data."""
from pathlib import Path
import json, re
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
modules=['camcam','puzzle','wrapped','club','pastry','travel','lego','memories','pharmacy','hunt','crossword','kpop','dossiers','rest','quiz','restaurant','bingo','prints','cinema','plant','oracle','capsule','luchon','book']
admin=[dict(day=i+1,gift_title='Cadeau test '+str(i+1),gift_type='interactive',gift_content={'module':m},is_published=False,word='TESTS',hint='test',started=False) for i,m in enumerate(modules)]
admin[5]['gift_content']['stops']=[dict(name='Ville A',description='Test A',coords=[2.35,48.85],date='2026-01-03'),dict(name='Ville B',description='Test B',coords=[1.44,43.6],date='2026-03-03')]
admin[1]['gift_content']['photo']='02/puzzle.webp'
admin[7]['gift_content']['photos']=[dict(id=i,title='Souvenir test '+str(i),path=f'08/{i:02}.webp') for i in range(1,21)]
mock='''window.supabase={createClient:()=>({auth:{getSession:async()=>({data:{session:{access_token:'aaa.bbb.ccc'}}}),onAuthStateChange:()=>{},signOut:async()=>({})},rpc:async(name,args)=>({data:name==='advent_me'?{user_id:'test-user',role:'admin'}:name==='advent_calendar'?{days:Array.from({length:24},(_,i)=>({day:i+1,status:'available',available:true}))}:name==='advent_admin'?ADMIN:name==='advent_memories'?{submitted:true,own_ranking:[1,2,3],other_submitted:false}:name==='advent_progress_get'?{state:{},revision:0}:null}),storage:{from:()=>({createSignedUrl:async()=>({data:{signedUrl:'https://test.invalid/mock.png'}})})}})};'''.replace('ADMIN',json.dumps(admin,ensure_ascii=False))
posts=[]; errors=[]; tiles=[]
def route(r):
 u=urlparse(r.request.url)
 if 'supabase.min.js' in u.path:return r.fulfill(status=200,content_type='application/javascript',body=mock)
 if u.hostname=='tile.openstreetmap.org':tiles.append(u.path);return r.fulfill(status=404,body='tile simulated unavailable')
 if u.hostname!='test.invalid':return r.abort()
 if u.path=='/api/gift':
  q=parse_qs(u.query);m=q['module'][0];assert r.request.method=='POST';assert 'aaa.bbb.ccc' not in r.request.url;assert 'access_token=aaa.bbb.ccc' in r.request.post_data;assert q['preview']==['1'];assert r.request.headers.get('origin')=='https://test.invalid';posts.append(m)
  s=(root/(m+'.html')).read_text();pat=r'<head(?:\s[^>]*)?>' if re.search(r'<head(?:\s[^>]*)?>',s,re.I) else r'<html(?:\s[^>]*)?>';s=re.sub(pat,lambda m:m.group(0)+'<base href="/">',s,count=1,flags=re.I);return r.fulfill(status=200,content_type='text/html',body=s)
 if u.path=='/mock.png':return r.fulfill(status=200,content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"><rect width="120" height="80" fill="#d5bba0"/></svg>')
 f=root/'public'/u.path.lstrip('/') if u.path!='/' else root/'public'/'index.html'
 if f.is_file():return r.fulfill(status=200,body=f.read_bytes(),content_type={'html':'text/html','js':'application/javascript','css':'text/css'}[f.suffix[1:]])
 return r.fulfill(status=404,body='Not found')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1200,'height':900});page.set_default_timeout(6000);page.on('pageerror',lambda e: errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.route('**/*',route);page.goto('https://test.invalid/',wait_until='domcontentloaded');page.locator('#settingsBtn').click();page.locator('#settings').wait_for(state='visible');print('PASS: authenticated admin mock')
 def preview(day):
  page.locator('#editDay').select_option(str(day));page.locator('#previewBtn').click();page.locator('#previewContent iframe').wait_for();f=page.frame_locator('#previewContent iframe');f.locator('body').wait_for();page.wait_for_function("document.querySelector('#previewContent iframe')?.contentWindow?.location.pathname==='/api/gift'");return f
 def close():
  page.locator('#preview [data-close="preview"]').click();page.locator('#previewContent iframe').wait_for(state='detached')
 f=preview(4);f.get_by_role('button',name='Ludothèque',exact=True).click();f.get_by_role('button',name='Unlock!',exact=True).first.click();f.get_by_text('Catalogue Unlock! · 59 scénarios').click();f.locator('#catalogBox42').select_option('Escape Adventures');f.get_by_role('button',name='Ajouter cette collection').click();assert f.get_by_text('La Formule',exact=True).count()>=1;# existing saved entries and duplicate-safe
 assert f.locator('#catalogList42 button:disabled').count()==3;close();print('PASS: Club catalog, box import, no duplicates, frame closure')
 f=preview(6);f.get_by_role('button',name='Carte détaillée').click();f.get_by_role('link',name='OpenStreetMap contributors').wait_for();f.get_by_role('button',name='Carte hors ligne').click();f.get_by_text('Fond géographique : Natural Earth').wait_for();close();print('PASS: Travel map mode, attribution, fallback')
 for day in [21,22,2,8,24]:
  f=preview(day);f.locator('body').wait_for();page.wait_for_timeout(300);close();print('PASS: preview '+str(day))
 assert posts==['club','travel','oracle','capsule','puzzle','memories','book'],posts
 assert not errors,errors
 print('PASS: 7 protected iframe POST navigations, no browser JS errors')
 b.close()
