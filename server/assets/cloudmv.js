/* v1.8.35 🌐 인터넷으로 코트 옮기기 (공유기가 끊겨 본부가 코트를 못 볼 때)
   홈페이지(대회 편성 → 카드를 누르면 나오는 정보 칸)에서 「대회 중 코트 옮기기」를 누르면 요청이 Supabase(field_backups 표)에 올라갑니다.
   ① 보내는 코트: 요청을 보고 부문을 찾아 「보내기」를 눌러야 명단이 올라감 (경기 시작한 부문은 못 보냄)
   ② 받는 코트: 「받기」를 눌러야 들어옴 · 넣기 전에 명단을 저장해 둠(↩ 되돌리기) · 들어온 사람 수를 확인
   ③ 보내는 코트: 받는 코트가 같은 사람 수를 받았다고 답한 뒤에야 자기 명단에서 뺌 (그 전에는 그대로 둠)
   한 줄씩 따로 씀 (요청=홈페이지 · src=보내는 코트 · dst=받는 코트) → 서로 덮어쓰지 않음 */
(function(){
if(window.__KSCMV)return;window.__KSCMV=1;
const URL_='https://nwdptjumclgzbwbsaoxr.supabase.co',KEY='sb_publishable_IdccZOLa0qHGA80kLLD15g__obCiOiG',LS='ks_reg_auth';
const g=n=>{try{return (0,eval)(n);}catch(e){return undefined;}};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const say=m=>{try{(window.toast||g('toast'))(m);}catch(e){}};
const FIELD=()=>!!(window.KS_FIELD&&window.KS_FIELD.status);
const COURT=()=>String((window.KS_FIELD&&KS_FIELD.court)||'').toUpperCase();
const APPK=()=>{try{const F=window.KS_FIELD;if(F&&/^(poomsae|kyorugi|gyeokpa)$/.test(F.app||''))return F.app;}catch(e){}
  return g('SHEETS')!==undefined?'poomsae':g('matchesOf')!==undefined?'kyorugi':g('planOf')!==undefined?'gyeokpa':'poomsae';};
const onAdmin=()=>/^#?admin/.test(location.hash||'#admin');
const LK=k=>'ks_cmv_'+APPK()+'_'+k;
const getL=k=>{try{return localStorage.getItem(LK(k));}catch(e){return null;}},setL=(k,v)=>{try{localStorage.setItem(LK(k),v);}catch(e){}};
/* 로그인 (「접수 홈페이지에서 가져오기」와 같은 계정) */
function auth(){try{return JSON.parse(localStorage.getItem(LS)||'null');}catch(e){return null;}}
async function token(){let A=auth();if(!A)return null;if(Date.now()<A.x-60000)return A.t;
  const r=await fetch(URL_+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{apikey:KEY,'Content-Type':'application/json'},body:JSON.stringify({refresh_token:A.r})});
  if(!r.ok){if(r.status>=400&&r.status<500){try{localStorage.removeItem(LS);}catch(e){}}return null;}
  const j=await r.json();A={...A,t:j.access_token,r:j.refresh_token,x:Date.now()+(j.expires_in||3600)*1000};try{localStorage.setItem(LS,JSON.stringify(A));}catch(e){}return A.t;}
const H=t=>({apikey:KEY,Authorization:'Bearer '+t,'Content-Type':'application/json'});
async function list(t){const since=new Date(Date.now()-8*3600e3).toISOString();
  const r=await fetch(URL_+'/rest/v1/field_backups?select=comp,court,app,data,updated_at&comp=like.'+encodeURIComponent('MV|')+'*&updated_at=gte.'+encodeURIComponent(since),{headers:H(t),cache:'no-store'});
  if(!r.ok)throw new Error('HTTP '+r.status);return await r.json();}
async function put(t,comp,court,app,data){const r=await fetch(URL_+'/rest/v1/field_backups?on_conflict=comp,court,app',{method:'POST',headers:{...H(t),Prefer:'resolution=merge-duplicates,return=minimal'},
    body:JSON.stringify({comp,court,app,file:'move',data,saved_at:new Date().toISOString(),updated_at:new Date().toISOString()})});
  if(!r.ok)throw new Error('인터넷으로 보내지 못했습니다 (HTTP '+r.status+')');}
/* 이름 맞추기: 앞 번호·「· 1조」·띄어쓰기를 빼고 비교. 홈페이지 묶음 이름의 「·」 조각이 모두 들어 있으면 같은 부문 */
const norm=s=>String(s||'').replace(/^\s*\d{1,3}\s+/,'').replace(/·\s*\d+\s*조\s*$/,'').replace(/[\s·()\-_/]/g,'').replace(/남자/g,'남').replace(/여자/g,'여').replace(/학년부/g,'학년').toLowerCase();
function matchDivs(label){const S=g('S');if(!S||!Array.isArray(S.divs))return [];const parts=String(label||'').split('·').map(norm).filter(Boolean);if(!parts.length)return [];
  return S.divs.filter(d=>{const n=norm(d.name);return parts.every(p=>n.includes(p)||p.includes(n));});}
const idsOf=d=>Array.isArray(d.order)?d.order.slice():[];
function started(d){try{const f=g('divHasResults');if(typeof f==='function'&&f(d))return true;}catch(e){}
  try{const c=g('curOf');const cur=typeof c==='function'?c():null;if(cur&&cur.divId===d.id)return true;}catch(e){}
  try{const L=g('live');if(typeof L==='function'){const x=L();if(x&&x.divId===d.id)return true;}}catch(e){}return false;}
function rowsFor(divs){const O=window.KS_OPS,S=g('S');if(!O||!O.cols||!S)return null;const by=new Map((S.roster||[]).map(a=>[a.id,a]));
  const R=[[...O.cols,'부문']];for(const d of divs)for(const id of idsOf(d)){const a=by.get(id);if(a)R.push([...O.rowOf(a),d.name]);}return R;}
/* ---------- 화면 (아래 왼쪽 알림) ---------- */
const css=document.createElement('style');css.textContent=`.kscm{position:fixed;left:16px;bottom:64px;z-index:9991;max-width:min(600px,calc(100vw - 32px));background:var(--surface,#fff);color:var(--ink,#111);
  border:3px solid #3B82F6;border-radius:16px;padding:14px 16px;box-shadow:0 18px 50px rgba(0,0,0,.5);display:flex;flex-direction:column;gap:9px;font-size:14px}
.kscm b.t{font-size:17px}.kscm .m{color:var(--muted,#666);font-size:13px;line-height:1.5}.kscm .bb{display:flex;gap:8px;flex-wrap:wrap}.kscm .bb .btn{min-height:42px}
.kscm .nm{max-height:110px;overflow:auto;font-size:12.5px;background:rgba(0,0,0,.05);border-radius:8px;padding:6px 8px;line-height:1.5}
.kscm label{display:flex;gap:6px;align-items:center;font-weight:700}.kscm.warn{border-color:#E8B04A}.kscm.bad{border-color:#E5484D}
.kscm-chip{position:fixed;right:14px;bottom:14px;z-index:9989;background:#0f1729;color:#cfe0ff;border:1px solid #3B82F6;border-radius:999px;padding:5px 11px;font-size:12px;font-weight:800;cursor:pointer;opacity:.85}`;
(document.head||document.documentElement).appendChild(css);
let BOX=null,BOXK='',CHIP=null,BUSY=false,LAST=[],ERR='';
function show(k,html,cls){if(BOX&&BOXK===k)return;hide();BOX=document.createElement('div');BOX.className='kscm '+(cls||'');BOX.innerHTML=html;BOXK=k;document.body.appendChild(BOX);}
function hide(){if(BOX){BOX.remove();BOX=null;BOXK='';}}
function chip(txt,title){if(!txt){if(CHIP){CHIP.remove();CHIP=null;}return;}if(!CHIP){CHIP=document.createElement('div');CHIP.className='kscm-chip';CHIP.dataset.cmv='login';document.body.appendChild(CHIP);}CHIP.textContent=txt;CHIP.title=title||'';}
/* ---------- 차례 ---------- */
async function tick(){if(BUSY||!FIELD()||!onAdmin()||g('KIOSK'))return;const C=COURT();if(!C)return;
  if(!navigator.onLine){chip('');return;}
  let t=null;try{t=await token();}catch(e){}
  if(!t){chip('🌐 인터넷 코트 옮기기: 로그인 필요','접수 홈페이지 관리자 계정으로 한 번 로그인하면, 공유기가 끊겼을 때 홈페이지에서 코트 옮기기를 받을 수 있습니다');return;}
  chip('');BUSY=true;
  try{const rows=await list(t);ERR='';const M={};rows.forEach(r=>{const [id,role]=String(r.court).split('|');if(!id||!role)return;(M[id]=M[id]||{id,comp:r.comp})[role]=r;});
    LAST=Object.values(M);await step(t,C);}
  catch(e){ERR=e.message||String(e);}
  finally{BUSY=false;}}
async function step(t,C){const app=APPK();let shown=false;
  for(const m of LAST){const rq=m.req&&m.req.data,sr=m.src&&m.src.data,ds=m.dst&&m.dst.data;if(!rq||rq.app!==app||rq.cancel)continue;
    /* ① 보내는 코트 */
    if(rq.from===C){
      if(!sr){if(getL(m.id+'_no'))continue;const ds0=matchDivs(rq.div);if(!ds0.length)continue;if(shown)continue;shown=true;
        const n=ds0.reduce((a,d)=>a+idsOf(d).length,0),st=ds0.filter(started);
        show('ask'+m.id,`<b class="t">🌐 홈페이지 요청 · ${esc(rq.from)}코트 → ${esc(rq.to)}코트</b>
          <div class="m">「${esc(rq.div)}」을(를) ${esc(rq.to)}코트로 옮겨 달라는 요청입니다. 보낼 부문을 확인해 주세요.</div>
          <div class="nm">${ds0.map(d=>`<label><input type="checkbox" data-cmvd="${esc(d.id)}" ${started(d)?'disabled':'checked'}> ${esc(d.name)} · ${idsOf(d).length}명${started(d)?' · <span style="color:#E5484D">이미 시작 — 못 보냄</span>':''}</label>`).join('')}</div>
          <div class="m">「보내기」를 눌러도 <b>${esc(rq.to)}코트가 받았다고 답할 때까지 이 코트 명단에는 그대로 남아 있습니다</b>.</div>
          <div class="bb"><button class="btn primary" data-cmv="send" data-id="${esc(m.id)}">📤 보내기 (${n-st.reduce((a,d)=>a+idsOf(d).length,0)}명)</button><button class="btn" data-cmv="no" data-id="${esc(m.id)}">안 보냄</button><button class="btn" data-cmv="hide">나중에</button></div>`);continue;}
      if(sr.state==='offer'&&ds&&ds.state==='taken'&&!getL(m.id+'_rm')){await removeHere(t,m,sr,ds);continue;}
      if(sr.state==='offer'&&ds&&ds.state==='err'&&!getL(m.id+'_seenerr')){setL(m.id+'_seenerr','1');show('derr'+m.id,`<b class="t">⚠ ${esc(rq.to)}코트가 받지 못했습니다</b><div class="m">${esc(ds.err||'')}<br>이 코트 명단은 그대로입니다. 이 코트에서 계속 진행하시면 됩니다.</div><div class="bb"><button class="btn" data-cmv="hide">확인</button></div>`,'warn');}
      continue;}
    /* ② 받는 코트 */
    if(rq.to===C&&sr&&sr.state==='offer'&&(!ds||ds.state==='wait')){if(getL(m.id+'_taken')){await put(t,m.comp,m.id+'|dst',app,{state:'taken',n:Number(getL(m.id+'_taken'))||0,court:C,at:Date.now()});continue;}
      if(shown||getL(m.id+'_later_until')>Date.now())continue;shown=true;const nm=(sr.rows||[]).slice(1).map(r=>r[1]||r[0]).filter(Boolean);
      show('take'+m.id,`<b class="t">🌐 ${esc(sr.from)}코트에서 부문이 왔습니다 → ${esc(C)}코트</b>
        <div class="m">${(sr.divs||[]).map(esc).join(' · ')} · <b>${sr.n}명</b></div><div class="nm">${nm.map(esc).join(' · ')}</div>
        <div class="m">「받기」를 누르면 지금 명단을 먼저 저장한 뒤(선수 등록 「↩ 되돌리기」로 되돌릴 수 있음) <b>지금 하고 있는 경기는 그대로 두고</b> 이 코트 명단에 추가합니다.${app==='poomsae'?' 음원이 필요한 종목이면 받은 뒤 「접수 홈페이지 음원 받기」를 한 번 눌러 주세요.':''}</div>
        <div class="bb"><button class="btn primary" data-cmv="take" data-id="${esc(m.id)}">📥 받기</button><button class="btn" data-cmv="later" data-id="${esc(m.id)}">나중에 (1분)</button></div>`);}}
  if(!shown&&BOX&&/^(ask|take)/.test(BOXK)){const id=BOXK.replace(/^(ask|take)/,'');const m=LAST.find(x=>x.id===id);const rq=m&&m.req&&m.req.data;
    if(!m||!rq||rq.cancel||(BOXK.startsWith('ask')&&m.src)||(BOXK.startsWith('take')&&m.dst&&m.dst.data.state!=='wait'))hide();}}
/* ③ 보내는 코트: 받는 코트가 같은 사람 수를 받았을 때만 뺌 */
async function removeHere(t,m,sr,ds){const app=APPK(),S=g('S');setL(m.id+'_rm','1');
  try{if(Number(ds.n)!==Number(sr.n)){await put(t,m.comp,m.id+'|src',app,{...sr,state:'mismatch',err:`보낸 ${sr.n}명 · 받은 ${ds.n}명`,at:Date.now()});
      show('mm'+m.id,`<b class="t">⚠ 사람 수가 맞지 않아 이 코트 명단에서 빼지 않았습니다</b><div class="m">보낸 ${sr.n}명 · ${esc(ds.court||'')}코트가 받은 ${ds.n}명<br>두 코트 명단을 확인한 뒤, 이 코트에서 그 부문을 직접 지워 주세요.</div><div class="bb"><button class="btn" data-cmv="hide">확인</button></div>`,'bad');return;}
    const divs=(sr.divIds||[]).map(id=>S.divs.find(d=>d.id===id)).filter(Boolean);
    if(divs.some(started)){await put(t,m.comp,m.id+'|src',app,{...sr,state:'conflict',err:'그사이 이 코트에서 경기를 시작함',at:Date.now()});
      show('cf'+m.id,`<b class="t">⚠ 그사이 이 코트에서 경기를 시작해서 빼지 않았습니다</b><div class="m">${esc(ds.court||'')}코트에도 같은 부문이 들어갔습니다. 한 코트에서만 진행하도록 다른 코트의 그 부문을 지워 주세요.</div><div class="bb"><button class="btn" data-cmv="hide">확인</button></div>`,'bad');return;}
    const ids=new Set(divs.flatMap(idsOf));try{g('rosterSnap')(`코트 옮김(인터넷): ${(sr.divs||[]).join(', ')} → ${ds.court}코트`);}catch(e){}
    const listR=S.roster.filter(a=>!ids.has(a.id));await g('saveRoster')(listR);try{S.roster=listR;S.athIdx=null;}catch(e){}await g('regenerateDivs')();
    try{g('addLog')('부문 옮김',(sr.divs||[]).join(', '),`${ds.court}코트로 (인터넷)`);}catch(e){}
    await put(t,m.comp,m.id+'|src',app,{...sr,state:'removed',at:Date.now()});try{g('render')();}catch(e){}
    show('done'+m.id,`<b class="t">✅ ${esc(ds.court)}코트로 옮겼습니다</b><div class="m">${(sr.divs||[]).map(esc).join(' · ')} · ${sr.n}명<br>${esc(ds.court)}코트가 받은 것을 확인한 뒤 이 코트 명단에서 뺐습니다. (선수 등록 「↩ 되돌리기」로 되돌릴 수 있습니다)</div><div class="bb"><button class="btn" data-cmv="hide">확인</button></div>`);}
  catch(e){try{localStorage.removeItem(LK(m.id+'_rm'));}catch(x){}say(e.message||String(e));}}
document.addEventListener('click',async e=>{const b=e.target.closest&&e.target.closest('[data-cmv]');if(!b)return;const a=b.dataset.cmv,id=b.dataset.id;
  if(a==='hide'){hide();return;}
  if(a==='login'){try{const R=window.KS_REGIMPORT;if(R&&R.open)R.open();else say('「선수 등록」의 「🌐 접수 홈페이지에서 가져오기」에서 로그인해 주세요');}catch(x){}return;}
  const m=LAST.find(x=>x.id===id);if(!m)return;const app=APPK(),C=COURT();b.disabled=true;
  try{const t=await token();if(!t)throw new Error('로그인이 필요합니다');const rq=m.req.data;
    if(a==='no'){setL(id+'_no','1');await put(t,m.comp,id+'|src',app,{state:'reject',from:C,to:rq.to,at:Date.now()});hide();say('보내지 않겠다고 홈페이지에 알렸습니다');return;}
    if(a==='later'){setL(id+'_later_until',String(Date.now()+60000));hide();return;}
    if(a==='send'){const S=g('S'),pick=[...BOX.querySelectorAll('[data-cmvd]')].filter(x=>x.checked&&!x.disabled).map(x=>x.dataset.cmvd);
      const divs=pick.map(i=>S.divs.find(d=>d.id===i)).filter(Boolean).filter(d=>!started(d));if(!divs.length)throw new Error('보낼 부문을 하나 이상 골라 주세요 (시작한 부문은 못 보냅니다)');
      const R=rowsFor(divs);if(!R||R.length<2)throw new Error('보낼 선수가 없습니다');
      await put(t,m.comp,id+'|src',app,{state:'offer',from:C,to:rq.to,divs:divs.map(d=>d.name),divIds:divs.map(d=>d.id),n:R.length-1,rows:R,at:Date.now()});
      hide();say(`${rq.to}코트로 ${R.length-1}명을 보냈습니다 · ${rq.to}코트가 받으면 이 코트 명단에서 뺍니다`);return;}
    if(a==='take'){const sr=m.src.data;if(getL(id+'_taking')){throw new Error('이미 받는 중입니다. 잠시 뒤 선수 등록 화면을 확인해 주세요');}setL(id+'_taking','1');
      try{try{g('rosterSnap')(`코트 옮김(인터넷) 받기 전: ${sr.from}코트 ${(sr.divs||[]).join(', ')}`);}catch(x){}
        const before=(g('S').roster||[]).length;const RI=window.KS_REGIMPORT;const ui0=g('ui');if(ui0)ui0.importRows=null;
        await RI.feed(RI.toFile(sr.rows,`${sr.from}코트_옮김.xlsx`));let rows=null;for(let i=0;i<50;i++){const u=g('ui');rows=u&&u.importRows;if(rows&&rows.length)break;await new Promise(x=>setTimeout(x,100));}
        if(!rows||!rows.length)throw new Error('받은 명단을 읽지 못했습니다');
        if(rows.length!==sr.n)throw new Error(`받은 명단 수가 다릅니다 (보낸 ${sr.n}명 · 읽은 ${rows.length}명) — 넣지 않았습니다`);
        await g('ACT').importAdd();const after=(g('S').roster||[]).length;
        setL(id+'_taken',String(rows.length));await put(t,m.comp,id+'|dst',app,{state:'taken',n:rows.length,court:C,added:after-before,at:Date.now()});
        hide();say(`${sr.from}코트에서 ${rows.length}명을 받았습니다 · 지금 하던 경기는 그대로입니다`);}
      catch(err){try{localStorage.removeItem(LK(id+'_taking'));}catch(x){}await put(t,m.comp,id+'|dst',app,{state:'err',err:err.message||String(err),court:C,at:Date.now()}).catch(()=>{});throw err;}}}
  catch(err){say(err.message||String(err));b.disabled=false;}});
setInterval(()=>{tick().catch(()=>{});},8000);setTimeout(()=>{tick().catch(()=>{});},4000);
window.KS_CMV={tick,state:()=>({LAST,ERR}),matchDivs,norm};
})();
