/* v1.8.82 공유 코트 · 조 잡기 (품새·격파·겨루기 공통)
   본부가 「📡 모든 코트에 같은 명단」으로 보낸 명단을 가져오면 이 코트는 공유 코트가 됩니다.
   - 코트에서 조(부문)를 시작하면 본부에 「이 조 잡기」를 알립니다. 먼저 잡은 코트가 그 조를 갖고, 다른 코트에서는 잠깁니다.
   - 조가 끝나면 「끝남」으로 바뀝니다. 잘못 잡은 조는 「🔓 놓기」(아직 점수가 없을 때).
   - 본부 연결이 끊기면 새 조는 잡을 수 없고, 이미 잡은 조는 계속 진행합니다. */
window.KS_CLAIM=(function(){
  {const st=document.createElement('style');st.textContent=`#ksClaimBar{position:fixed;right:200px;top:14px;z-index:9980;display:flex;gap:12px;align-items:center;flex-wrap:wrap;justify-content:center;
    background:#0F1A33;color:#E8EEFF;border:1.5px solid #3D6BFF;border-radius:999px;padding:5px 14px;font:700 12.5px/1.3 "Noto Sans KR",sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.35);pointer-events:none;max-width:96vw}
    #ksClaimBar .ok{color:#3BE38B}#ksClaimBar .bad{color:#FF6B6B}#ksClaimBar.off{border-color:#FF6B6B;background:#3A0E12}
    .kclk{display:inline-block;background:#ECEEF2;color:#5A6172;border:1px solid #D5D9E2;border-radius:999px;padding:1px 9px;font-size:11.5px;font-weight:800}
    .kclk.me,.kclk.run{background:#E3ECFF;color:#1F4FD8;border-color:#9DB6FF}.kclk.done{background:#DDF7E8;color:#0E7A3F;border-color:#8FD9AE}`;
  (document.head||document.documentElement).appendChild(st);}
  const F=window.KS_FIELD||{},APP=F.app||'';
  if(!/^(poomsae|kyorugi|gyeokpa)$/.test(APP)||F.role!=='court')return {shared:()=>false,ok:()=>true,assign:()=>({}),pull:async()=>({ok:true}),owner:()=>null,mine:()=>false,lockedBy:()=>'',claim:async()=>({ok:true}),release:async()=>({ok:true}),setDoneFn:()=>{},state:()=>null};
  const C={shared:false,online:false,court:F.court||'',table:{claims:{},divs:[]},err:'',sig:'',doneFn:null,sent:{}};
  const g=n=>{try{return (0,eval)(n);}catch(e){return undefined;}};
  const rerender=()=>{try{const r=g('render');if(typeof r==='function')r();}catch(e){}drawBar();};
  async function chkShared(){try{const r=await fetch('api/get?path=inbox/roster',{cache:'no-store'});const j=await r.json();
      const on=!!(j&&j.exists&&j.data&&j.data.shared&&(j.data.done||j.data.add));if(on!==C.shared){C.shared=on;rerender();}}catch(e){}}
  function take(j){const t=j&&j.table&&typeof j.table==='object'?j.table:null;if(t)C.table={claims:t.claims||{},divs:t.divs||[],assign:t.assign||{}};
    C.online=!!(j&&j.online);C.err=(j&&j.error)||'';const sig=JSON.stringify([C.online,C.table.claims,C.table.assign]);if(sig!==C.sig){C.sig=sig;rerender();}}
  async function poll(){if(!C.shared){drawBar();return;}
    try{const r=await fetch('/api/claim?app='+APP,{cache:'no-store'});take(await r.json());}catch(e){take({online:false,error:'현장 프로그램에 연결하지 못했습니다'});}
    try{checkDone();}catch(e){}drawBar();}
  async function post(op,div){try{const r=await fetch('/api/claim',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({app:APP,op,div})});const j=await r.json();take(j);
      return j.ok?{ok:true}:{ok:false,error:j.error||'본부가 받지 않았습니다'};}catch(e){take({online:false});return {ok:false,error:'현장 프로그램에 연결하지 못했습니다'};}}
  const owner=div=>(C.table.claims||{})[div]||null;
  const mine=div=>{const o=owner(div);return !!(o&&o.court===C.court);};
  /* 다른 코트가 잡은 조면 그 코트 글자, 아니면 '' */
  const lockedBy=div=>{if(!C.shared)return '';const o=owner(div);return o&&o.court!==C.court?o.court:'';};
  async function claim(div){if(!C.shared||mine(div))return {ok:true};
    if(!C.online){await poll();if(!C.online)return {ok:false,error:'본부 노트북과 연결되어 있지 않아 새 조를 잡을 수 없습니다 (이미 잡은 조는 계속 진행할 수 있습니다)'};}
    const r=await post('claim',div);if(r.ok){try{(g('toast')||(()=>{}))(`🔗 「${div}」 조를 이 코트(${C.court})가 잡았습니다 · 다른 코트에서는 잠깁니다`);}catch(e){}}return r;}
  async function release(div){return post('release',div);}
  function checkDone(){if(!C.shared||!C.online||typeof C.doneFn!=='function')return;let names=[];try{names=C.doneFn()||[];}catch(e){return;}
    names.forEach(n=>{const o=owner(n);if(o&&o.court===C.court&&o.st!=='done'&&!C.sent[n]){C.sent[n]=1;post('done',n).finally(()=>setTimeout(()=>delete C.sent[n],8000));}});}
  /* 운영석 위 작은 표시줄 */
  let BAR=null;
  function drawBar(){const show=C.shared&&/^#?admin/.test(location.hash||'#admin');
    if(!show){if(BAR){BAR.remove();BAR=null;}return;}
    if(!BAR){BAR=document.createElement('div');BAR.id='ksClaimBar';BAR.className='notranslate';BAR.setAttribute('translate','no');document.body.appendChild(BAR);}
    const cl=Object.entries(C.table.claims||{}),my=cl.filter(([,o])=>o.court===C.court),run=my.filter(([,o])=>o.st!=='done').length,oth=cl.filter(([,o])=>o.court!==C.court).length;
    const all=(C.table.divs||[]).length,free=all?Math.max(0,all-cl.length):null;
    const h=`<b>🔗 공유 코트 · ${esc(C.court)}코트</b><span class="${C.online?'ok':'bad'}">${C.online?'● 본부 연결됨':'● 본부 연결 끊김 — 새 조를 잡을 수 없습니다'}</span><span>내 조 진행 ${run} · 끝 ${my.length-run}</span><span>다른 코트 ${oth}</span>${free!=null?`<span>남은 조 ${free}</span>`:''}`;
    if(BAR.innerHTML!==h)BAR.innerHTML=h;BAR.classList.toggle('off',!C.online);}
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  chkShared();setInterval(chkShared,4000);setInterval(poll,2000);setTimeout(poll,600);
  window.addEventListener('hashchange',drawBar);
  /* v1.9.11 다른 코트가 맡은 조를 이 코트로 가져오기 (아직 시작 안 한 조만) */
  async function pull(div){return await post('assign',div);}
  return {shared:()=>C.shared,online:()=>C.online,court:()=>C.court,owner,mine,lockedBy,claim,release,setDoneFn:f=>{C.doneFn=f;},state:()=>C,poll,assign:()=>C.table.assign||{},pull};
})();
