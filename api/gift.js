'use strict';
const fs=require('node:fs/promises');
const path=require('node:path');
const modules=Object.freeze({
  "puzzle": 2,
  "club": 4,
  "pastry": 5,
  "travel": 6,
  "lego": 7,
  "memories": 8,
  "pharmacy": 9,
  "hunt": 10,
  "crossword": 11,
  "kpop": 12,
  "dossiers": 13,
  "rest": 14,
  "quiz": 15,
  "restaurant": 16,
  "bingo": 17,
  "prints": 18,
  "cinema": 19,
  "plant": 20,
  "oracle": 21,
  "capsule": 22,
  "luchon": 23,
  "book": 24
});
const base='https://sjwnowjrhkvkanjzkgdg.supabase.co';
const key='sb_publishable_1lZRaCpSEMxpt4ZWmpBY9w_zZEDZJcV';
async function rpc(name,args,token){const r=await fetch(`${base}/rest/v1/rpc/${name}`,{method:'POST',headers:{apikey:key,Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify(args),signal:AbortSignal.timeout(10000)});if(!r.ok)throw Object.assign(new Error('RPC refusée'),{status:r.status});return r.json();}
async function authorize(module,preview,token,call=rpc){if(!Object.hasOwn(modules,module))return false;const profile=await call('advent_me',{},token);if(!profile||!['admin','player'].includes(profile.role))return false;if(preview)return profile.role==='admin';const gift=await call('advent_gift',{p_day:modules[module]},token);return gift?.ready===true&&gift?.content?.module===module;}
async function handler(req,res){res.setHeader('Cache-Control','private, no-store');res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('Referrer-Policy','strict-origin-when-cross-origin');res.setHeader('Content-Security-Policy',"frame-ancestors 'self'; base-uri 'self'; form-action 'self'");const fail=(code,msg)=>res.status(code).send(msg);if(req.method!=='POST')return fail(405,'Accès uniquement depuis le calendrier.');const q=req.query||{};const module=q.module;if(typeof module!=='string'||!Object.hasOwn(modules,module))return fail(404,'Cadeau inconnu.');const origin=req.headers.origin;const host=req.headers.host;if(!host||origin!==`https://${host}`)return fail(403,'Origine non autorisée.');let body=req.body;if(Buffer.isBuffer(body))body=body.toString('utf8');if(typeof body==='string')body=Object.fromEntries(new URLSearchParams(body));const token=body?.access_token;if(typeof token!=='string'||token.length>8192||!/^[-\w]+\.[-\w]+\.[-\w]+$/.test(token))return fail(401,'Session requise.');try{if(!await authorize(module,q.preview==='1',token))return fail(403,'Cadeau verrouillé.');const html=await fs.readFile(path.join(process.cwd(),module+'.html'),'utf8');res.setHeader('Content-Type','text/html; charset=utf-8');const baseTag='<base href="/">';const page=/<head(?:\s[^>]*)?>/i.test(html)?html.replace(/<head(?:\s[^>]*)?>/i,m=>m+baseTag):html.replace(/<html(?:\s[^>]*)?>/i,m=>m+baseTag);return res.status(200).send(page);}catch(e){return fail([401,403].includes(e.status)?403:503,'Impossible de vérifier le cadeau. Réessaie.');}}
module.exports=handler;module.exports.authorize=authorize;
