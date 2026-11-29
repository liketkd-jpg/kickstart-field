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
.kscm-chip{position:fixed;right:14px;bottom:112px;z-index:9989;background:#0f1729;color:#cfe0ff;border:1px solid #3B82F6;border-radius:999px;padding:5px 11px;font-size:12px;font-weight:800;cursor:pointer;opacity:.85}`;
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
/* ===================== 💾 저장 장치(USB)로 코트 옮기기 — 인터넷도 공유기도 안 될 때 =====================
   ① 보내는 코트: 「📤 보내기」 → 받을 코트·부문 고르기 → 파일 저장 (이 코트 명단은 그대로 둠)
   ② 받는 코트: 「📥 받기」 → 파일 고르기 → 종목·코트·사람 수 확인 → 명단 저장(↩ 되돌리기) 뒤 추가 → 큰 글씨 「확인 번호」
   ③ 보내는 코트: 「✅ 마무리」 → 받는 코트의 확인 번호를 넣어야 그때 이 코트에서 뺌 (경기를 시작했으면 안 뺌)
   막히면 아무것도 지우지 않음 · 같은 파일 두 번 받기·다른 코트/종목 파일·내가 만든 파일은 막음 */
const FO='ks_cmvf_out_',FI='ks_cmvf_in_';
const jget=k=>{try{return JSON.parse(localStorage.getItem(k+APPK())||'null');}catch(e){return null;}},jset=(k,v)=>{try{localStorage.setItem(k+APPK(),JSON.stringify(v));}catch(e){}};
const outs=()=>jget(FO)||[],ins=()=>jget(FI)||{};
const L8='ABCDEFGH';
let FM=null,FTAB='send',FPICK=new Set(),FTO='',FMSG='';
function courtsN(){try{const n=Number((g('SET')()||{}).courts)||0;return Math.min(8,Math.max(n,L8.indexOf(COURT())+1,5));}catch(e){return 5;}}
function pendingDivIds(){const o=new Set();outs().filter(x=>x.state==='out').forEach(x=>(x.divIds||[]).forEach(i=>o.add(i)));return o;}
function fbtn(){if(!FIELD()||!onAdmin()||g('KIOSK')){const b=document.getElementById('kscmf');if(b)b.remove();return;}let b=document.getElementById('kscmf');
  const nOut=outs().filter(x=>x.state==='out').length;
  if(!b){b=document.createElement('button');b.id='kscmf';b.type='button';b.dataset.cmf='open';b.className='kscmf';document.body.appendChild(b);}
  const t=`💾 코트 옮기기 (파일)${nOut?` · 마무리 ${nOut}`:''}`;if(b.textContent!==t)b.textContent=t;b.classList.toggle('warn',!!nOut);}
const css2=document.createElement('style');css2.textContent=`.kscmf{position:fixed;right:14px;bottom:70px;z-index:9988;background:#10192e;color:#dbe7ff;border:1px solid #6b8fd6;border-radius:999px;padding:7px 13px;font-size:12.5px;font-weight:800;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,.4)}
.kscmf.warn{background:#3a2a08;border-color:#E8B04A;color:#FFD27A}
.kscmm{position:fixed;inset:0;z-index:9995;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;padding:16px}
.kscmm .bx{background:var(--surface,#fff);color:var(--ink,#111);border-radius:18px;width:min(720px,100%);max-height:calc(100vh - 32px);overflow:auto;padding:18px;display:flex;flex-direction:column;gap:12px;box-shadow:0 30px 80px rgba(0,0,0,.6)}
.kscmm .tabs{display:flex;gap:6px;flex-wrap:wrap}.kscmm .tabs button{flex:1;min-height:46px;border-radius:12px;border:2px solid var(--line,#ccc);background:transparent;color:inherit;font-weight:900;font-size:15px;cursor:pointer}
.kscmm .tabs button.on{border-color:#3B82F6;background:rgba(59,130,246,.15)}
.kscmm .lst{max-height:300px;overflow:auto;border:1px solid var(--line,#ddd);border-radius:10px;padding:6px}.kscmm .lst label{display:flex;gap:8px;align-items:center;padding:6px;border-radius:8px;font-weight:700}
.kscmm .lst label.dis{opacity:.5}.kscmm .m{font-size:13px;color:var(--muted,#666);line-height:1.55}.kscmm .big{font-size:56px;font-weight:900;letter-spacing:8px;text-align:center;color:#3B82F6;line-height:1.1}
.kscmm .ok{border:2px solid #3CC57E;border-radius:12px;padding:12px}.kscmm .err{border:2px solid #E5484D;border-radius:12px;padding:12px;color:#E5484D;font-weight:800}
.kscmm .crt{display:flex;gap:6px;flex-wrap:wrap}.kscmm .crt button{min-width:56px;min-height:44px;border-radius:10px;border:2px solid var(--line,#ccc);background:transparent;color:inherit;font-weight:900;font-size:16px;cursor:pointer}.kscmm .crt button.on{border-color:#3B82F6;background:#3B82F6;color:#fff}
.kscmm input.code{font-size:28px;font-weight:900;letter-spacing:6px;width:160px;text-align:center}`;
(document.head||document.documentElement).appendChild(css2);
function fdraw(){if(!FM)return;const S=g('S'),C=COURT(),pend=pendingDivIds();let body='';
  if(FTAB==='send'){const ds=(S&&S.divs||[]);
    body=`<div class="m">이 <b>${esc(C)}코트</b>에서 다른 코트로 보낼 부문을 고르고 파일로 저장합니다. <b>파일을 저장해도 이 코트 명단은 그대로</b>이고, 받는 코트의 「확인 번호」를 「✅ 마무리」에 넣어야 그때 빠집니다.</div>
      <div><b>받을 코트</b><div class="crt">${L8.slice(0,courtsN()).split('').filter(x=>x!==C).map(x=>`<button type="button" class="${FTO===x?'on':''}" data-cmf="to" data-x="${x}">${x}</button>`).join('')}</div></div>
      <div><b>보낼 부문</b> <span class="m">(이미 시작한 부문 · 파일로 보내고 마무리 전인 부문은 고를 수 없습니다)</span><div class="lst">${ds.map(d=>{const st=started(d),pd=pend.has(d.id),dis=st||pd;
        return `<label class="${dis?'dis':''}"><input type="checkbox" data-cmfd="${esc(d.id)}" ${dis?'disabled':''} ${!dis&&FPICK.has(d.id)?'checked':''}> ${esc(d.name)} · ${idsOf(d).length}명${st?' · <span style="color:#E5484D">시작함</span>':pd?' · <span style="color:#E8B04A">파일로 보냄(마무리 전)</span>':''}</label>`;}).join('')||'<div class="m">부문이 없습니다</div>'}</div></div>
      <button type="button" class="btn primary" data-cmf="save" ${FTO&&[...FPICK].length?'':'disabled'} style="min-height:50px;font-size:16px">💾 파일로 저장 (${[...FPICK].length}개 부문 → ${FTO||'?'}코트)</button>`;}
  else if(FTAB==='take'){body=`<div class="m">다른 코트에서 만든 옮기기 파일(<b>.ksmove.json</b>)을 고르세요. 종목·받을 코트·사람 수를 확인한 뒤, <b>지금 명단을 먼저 저장</b>(선수 등록 「↩ 되돌리기」)하고 이 <b>${esc(C)}코트</b> 명단에 추가합니다. 하고 있던 경기는 그대로입니다.</div>
      <label class="btn primary" style="min-height:50px;font-size:16px;display:inline-flex;align-items:center;justify-content:center;cursor:pointer">📂 파일 고르기<input type="file" accept=".json,.ksmove" data-cmf="file" style="display:none"></label>
      ${Object.entries(ins()).filter(([k])=>!/_try$/.test(k)).slice(-5).reverse().map(([id,v])=>`<div class="m">받은 파일: ${esc(v.from)}코트 → ${esc((v.divs||[]).join(', '))} · ${v.n}명 · 확인 번호 <b>${esc(v.code)}</b></div>`).join('')}`;}
  else{const L=outs().filter(x=>x.state==='out');
    body=`<div class="m">받는 코트가 「받기」를 마치면 그 화면에 <b>확인 번호 4자리</b>가 크게 나옵니다. 그 번호를 여기에 넣어야 이 코트에서 그 부문을 뺍니다. 번호가 틀리거나 그사이 경기를 시작했으면 빼지 않습니다.</div>
      ${L.length?L.map(x=>`<div class="ok" style="border-color:#E8B04A"><b>${esc(C)}코트 → ${esc(x.to)}코트</b> · ${(x.divs||[]).map(esc).join(', ')} · ${x.n}명 <span class="m">(${new Date(x.at).toLocaleTimeString()})</span>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px"><input class="code" inputmode="numeric" maxlength="4" placeholder="0000" data-cmfc="${esc(x.id)}"><button type="button" class="btn primary" data-cmf="fin" data-id="${esc(x.id)}">✅ 확인 번호 넣고 마무리</button>
        <button type="button" class="btn" data-cmf="resave" data-id="${esc(x.id)}">💾 파일 다시 저장</button><button type="button" class="btn" data-cmf="drop" data-id="${esc(x.id)}">보내지 않기로 (취소)</button></div></div>`).join(''):'<div class="m">마무리할 것이 없습니다.</div>'}`;}
  FM.querySelector('.bd').innerHTML=(FMSG?FMSG:'')+body;
  FM.querySelectorAll('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===FTAB));}
function fopen(tab){FTAB=tab||FTAB;FMSG='';if(!FM){FM=document.createElement('div');FM.className='kscmm';FM.innerHTML=`<div class="bx"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><b style="font-size:19px">💾 저장 장치(USB)로 코트 옮기기 · ${esc(COURT())}코트</b><button type="button" class="btn" data-cmf="close">닫기</button></div>
  <div class="tabs"><button type="button" data-cmf="tab" data-t="send">📤 ① 보내기</button><button type="button" data-cmf="tab" data-t="take">📥 ② 받기</button><button type="button" data-cmf="tab" data-t="fin">✅ ③ 마무리</button></div><div class="bd"></div></div>`;document.body.appendChild(FM);}
  fdraw();}
function fclose(){if(FM){FM.remove();FM=null;}FPICK=new Set();FTO='';FMSG='';fbtn();}
async function fsave(name,text){const blob=new Blob([text],{type:'application/json'});
  if(window.showSaveFilePicker){try{const h=await showSaveFilePicker({suggestedName:name,types:[{description:'코트 옮기기 파일',accept:{'application/json':['.json']}}]});const w=await h.createWritable();await w.write(blob);await w.close();return 'picked';}
    catch(e){if(e&&e.name==='AbortError')return '';}}
  const DL=window.claude&&window.claude.downloads;if(DL&&DL.save){await DL.save({filename:name,data:blob});return 'dl';}
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>a.remove(),3000);return 'dl';}
const fname=f=>`코트옮기기_${f.from}에서${f.to}로_${(f.divs[0]||'').replace(/[\\/:*?"<>|]/g,'_').slice(0,40)}${f.divs.length>1?`_외${f.divs.length-1}`:''}_${f.code}.ksmove.json`;
const msgOk=h=>`<div class="ok">${h}</div>`,msgErr=h=>`<div class="err">${h}</div>`;
async function fimport(file){const S=g('S'),C=COURT(),app=APPK();let f;
  try{f=JSON.parse(await file.text());}catch(e){throw new Error('옮기기 파일이 아니거나 망가진 파일입니다 (넣지 않았습니다)');}
  if(!f||f.kind!=='ksmove'||!Array.isArray(f.rows)||!f.id)throw new Error('코트 옮기기 파일이 아닙니다 (넣지 않았습니다)');
  if(f.app!==app)throw new Error(`이 파일은 ${({poomsae:'품새',gyeokpa:'격파',kyorugi:'겨루기'})[f.app]||f.app} 앱 파일입니다. 그 앱의 「받기」에서 넣어 주세요 (넣지 않았습니다)`);
  if(f.from===C)throw new Error('이 코트에서 만든 파일입니다. 받는 코트 노트북에서 넣어 주세요 (넣지 않았습니다)');
  if(f.to!==C)throw new Error(`이 파일은 ${f.to}코트로 보내는 파일입니다. 이 노트북은 ${C}코트입니다 (넣지 않았습니다)`);
  if(f.rows.length-1!==Number(f.n))throw new Error('파일 안의 사람 수가 맞지 않습니다 (넣지 않았습니다)');
  const done=ins()[f.id];if(done)return {again:true,f,code:done.code};
  if(ins()[f.id+'_try']&&!confirm(`이 파일은 전에 넣다가 중간에 멈춘 적이 있습니다.\n선수 등록에서 「${(f.divs||[])[0]||''}」 선수들이 이미 들어와 있는지 먼저 확인해 주세요.\n\n들어와 있지 않을 때만 「확인」을 눌러 다시 넣으세요.`))throw new Error('넣지 않았습니다 — 선수 등록에서 먼저 확인해 주세요');
  const I0=ins();I0[f.id+'_try']={at:Date.now()};jset(FI,I0);
  try{g('rosterSnap')(`코트 옮김(파일) 받기 전: ${f.from}코트 ${(f.divs||[]).join(', ')}`);}catch(e){}
  const before=(S.roster||[]).length,RI=window.KS_REGIMPORT;const ui0=g('ui');if(ui0)ui0.importRows=null;
  await RI.feed(RI.toFile(f.rows,`${f.from}코트_옮김.xlsx`));let rows=null;for(let i=0;i<50;i++){const u=g('ui');rows=u&&u.importRows;if(rows&&rows.length)break;await new Promise(x=>setTimeout(x,100));}
  if(!rows||!rows.length)throw new Error('파일 명단을 읽지 못했습니다 (넣지 않았습니다)');
  if(rows.length!==Number(f.n)){try{g('ui').importRows=null;}catch(e){}throw new Error(`파일 명단 수가 다릅니다 (파일 ${f.n}명 · 읽은 ${rows.length}명) — 넣지 않았습니다`);}
  await g('ACT').importAdd();const added=(g('S').roster||[]).length-before;
  const I=ins();I[f.id]={code:f.code,from:f.from,divs:f.divs,n:f.n,added,at:Date.now()};jset(FI,I);try{g('addLog')('부문 받음',(f.divs||[]).join(', '),`${f.from}코트에서 (파일)`);}catch(e){}
  return {f,code:f.code,added};}
async function ffinish(id,code){const L=outs(),x=L.find(o=>o.id===id);if(!x||x.state!=='out')throw new Error('마무리할 파일이 없습니다');
  if(String(code).trim()!==String(x.code))throw new Error('확인 번호가 맞지 않습니다. 받는 코트 화면의 4자리 번호를 다시 확인해 주세요 (빼지 않았습니다)');
  const S=g('S'),divs=(x.divIds||[]).map(i=>S.divs.find(d=>d.id===i)).filter(Boolean);
  if(divs.some(started))throw new Error(`그사이 이 코트에서 「${divs.filter(started).map(d=>d.name).join(', ')}」 경기를 시작해서 빼지 않았습니다. 한 코트에서만 진행하도록 ${x.to}코트의 그 부문을 지워 주세요`);
  if(divs.length){const ids=new Set(divs.flatMap(idsOf));try{g('rosterSnap')(`코트 옮김(파일): ${(x.divs||[]).join(', ')} → ${x.to}코트`);}catch(e){}
    const list=S.roster.filter(a=>!ids.has(a.id));await g('saveRoster')(list);try{S.roster=list;S.athIdx=null;}catch(e){}await g('regenerateDivs')();
    try{g('addLog')('부문 옮김',(x.divs||[]).join(', '),`${x.to}코트로 (파일 · 확인 번호 ${x.code})`);}catch(e){}}
  x.state='done';x.doneAt=Date.now();jset(FO,L);try{g('render')();}catch(e){}return {x,n:divs.length};}
document.addEventListener('click',async e=>{const b=e.target.closest&&e.target.closest('[data-cmf]');if(!b||b.tagName==='INPUT')return;const a=b.dataset.cmf;
  if(a==='open'){fopen(outs().some(x=>x.state==='out')?'fin':'send');return;}if(a==='close'){fclose();return;}
  if(a==='tab'){FTAB=b.dataset.t;FMSG='';fdraw();return;}if(a==='to'){FTO=b.dataset.x;fdraw();return;}
  const C=COURT(),app=APPK();
  try{if(a==='save'){const S=g('S'),divs=[...FPICK].map(i=>S.divs.find(d=>d.id===i)).filter(Boolean);
      if(!FTO||!divs.length)return;const bad=divs.filter(started);if(bad.length)throw new Error(`「${bad.map(d=>d.name).join(', ')}」은(는) 이미 시작해서 보낼 수 없습니다`);
      const R=rowsFor(divs);if(!R||R.length<2)throw new Error('보낼 선수가 없습니다');
      const f={kind:'ksmove',v:1,id:'f'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),app,comp:((g('SET')()||{}).name)||'',from:C,to:FTO,divs:divs.map(d=>d.name),divIds:divs.map(d=>d.id),n:R.length-1,rows:R,code:String(1000+Math.floor(Math.random()*9000)),at:Date.now()};
      b.disabled=true;const how=await fsave(fname(f),JSON.stringify(f));if(!how){b.disabled=false;FMSG=msgErr('저장을 취소했습니다 — 아무것도 바뀌지 않았습니다');fdraw();return;}
      const L=outs();L.push({...f,state:'out'});jset(FO,L);FPICK=new Set();FTAB='fin';
      FMSG=msgOk(`<b>💾 파일을 저장했습니다</b>${how==='dl'?' — 「다운로드」 폴더에 있으니 USB로 복사해 주세요':''}<br>${f.to}코트 노트북 「📥 ② 받기」에서 이 파일을 넣고, 거기 나오는 <b>확인 번호</b>를 아래에 넣어 주세요. 그 전에는 이 코트 명단에 그대로 남아 있습니다.`);fdraw();fbtn();return;}
    if(a==='resave'){const x=outs().find(o=>o.id===b.dataset.id);if(!x)return;const {state,...f}=x;const how=await fsave(fname(f),JSON.stringify(f));FMSG=how?msgOk('같은 파일을 다시 저장했습니다 (확인 번호도 같습니다)'):msgErr('저장을 취소했습니다');fdraw();return;}
    if(a==='drop'){const L=outs(),x=L.find(o=>o.id===b.dataset.id);if(!x)return;if(!confirm(`${x.to}코트로 보내지 않기로 할까요?\n이 코트 명단은 그대로이고, 그 부문을 다시 고를 수 있게 됩니다.\n(이미 ${x.to}코트에서 받았다면 ${x.to}코트에서 그 부문을 지워 주세요)`))return;x.state='drop';jset(FO,L);FMSG=msgOk('보내지 않기로 했습니다 — 이 코트 명단은 그대로입니다');fdraw();fbtn();return;}
    if(a==='fin'){const inp=FM.querySelector(`[data-cmfc="${b.dataset.id}"]`);b.disabled=true;const r=await ffinish(b.dataset.id,inp?inp.value:'');
      FMSG=msgOk(`<b>✅ 마무리했습니다</b> — ${r.x.to}코트가 받은 것을 확인하고 이 코트에서 「${(r.x.divs||[]).map(esc).join(', ')}」을(를) 뺐습니다. (선수 등록 「↩ 되돌리기」로 되돌릴 수 있습니다)`);fdraw();fbtn();return;}}
  catch(err){FMSG=msgErr(esc(err.message||String(err)));b.disabled=false;fdraw();}});
document.addEventListener('change',async e=>{const t=e.target;if(t.dataset&&t.dataset.cmfd){if(t.checked)FPICK.add(t.dataset.cmfd);else FPICK.delete(t.dataset.cmfd);fdraw();return;}
  if(t.dataset&&t.dataset.cmf==='file'&&t.files&&t.files[0]){const file=t.files[0];FMSG=msgOk('읽는 중…');fdraw();
    try{const r=await fimport(file);
      FMSG=r.again?msgOk(`<b>이미 받은 파일입니다</b> — 다시 넣지 않았습니다.<div class="big">${esc(r.code)}</div><div class="m" style="text-align:center">${esc(r.f.from)}코트 「✅ ③ 마무리」에 이 번호를 넣어 주세요</div>`)
        :r.added===Number(r.f.n)?msgOk(`<b>📥 ${esc(r.f.from)}코트에서 ${r.f.n}명을 받았습니다</b> — ${(r.f.divs||[]).map(esc).join(', ')}<div class="big">${esc(r.code)}</div><div class="m" style="text-align:center"><b>확인 번호</b> · ${esc(r.f.from)}코트 노트북 「✅ ③ 마무리」에 이 번호를 넣어야 ${esc(r.f.from)}코트에서 빠집니다</div>`)
        :msgErr(`⚠ 파일은 ${r.f.n}명인데 명단에는 ${r.added}명이 새로 들어갔습니다 (같은 선수가 이미 있었을 수 있음). 선수 등록에서 확인한 뒤, 맞으면 확인 번호 <b>${esc(r.code)}</b>를 ${esc(r.f.from)}코트에 알려 주세요. 틀리면 「↩ 되돌리기」로 되돌리세요.`);}
    catch(err){FMSG=msgErr(esc(err.message||String(err)));}
    t.value='';fdraw();try{g('render')();}catch(x){}}});
setInterval(()=>{try{fbtn();}catch(e){}},1500);
window.KS_CMVF={fimport,ffinish,outs,ins,fopen};
setInterval(()=>{tick().catch(()=>{});},8000);setTimeout(()=>{tick().catch(()=>{});},4000);
window.KS_CMV={tick,state:()=>({LAST,ERR}),matchDivs,norm};
})();
