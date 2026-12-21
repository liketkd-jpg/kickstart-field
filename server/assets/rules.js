/* v1.4.52 본부 「종목 설정」 받기 (품새·격파·겨루기 경기 앱 공통)
   본부에서 정한 설정(/api/rules)이 이 앱의 것보다 새로우면 대회 설정에 넣습니다.
   - 대회 기준(생활체육·협회·세계연맹)과 같은 도장 떨어뜨리기는 모든 종목 공통
   - 품새 앱: 공인 품새·자유 품새·태권체조·팀 대항 경연을 종목마다 따로 (경기 방식·진행 단계·진출 인원·심판 수·품새 수·추첨·시간)
   - 격파: 심판 수·예선 인원·조 인원·결선 인원 · 겨루기: 부심·방식·시간
   「아직 점수가 없는 부문」만 새 설정에 맞추고, 점수가 들어간 부문은 그대로 둡니다.
   운영석 화면에서만 처리합니다 (심판·전광판 기기는 대회 설정을 따라 바뀜). */
(function(){
  if(!window.KS_FIELD)return;
  const APPK=location.pathname.split('/').filter(Boolean)[0]||'';
  if(!/^(poomsae|gyeokpa|kyorugi)$/.test(APPK))return;
  const g=n=>{try{return (0,eval)(n);}catch(e){return undefined;}};
  const say=m=>{try{(window.toast||g('toast'))(m);}catch(e){}};
  const isAdmin=()=>{const h=location.hash||'';return /^#admin/.test(h)||h===''||h==='#';};
  const TEAM={gym:1,team100:1},PT=['recognized','freestyle','gym','team100'];
  const num=(v,d)=>{const n=Number(v);return isFinite(n)&&n>0?n:d;};
  let busy=false,lastAt=0;
  function want(set,d){const tf=set.typeFormat||{},tp=set.typePoom||{},tc=set.typeCut||{},ta=set.typeAdv||{};
    const w={format:TEAM[d.type]?'cutoff':(tf[d.type]||set.format||'cutoff'),poomsae:TEAM[d.type]?1:(tp[d.type]||set.poomsae||1)};
    if(tc[d.type])w.cut=tc[d.type];if(ta[d.type])w.adv=Number(ta[d.type]);return w;}
  async function fixDivs(S){const set=S.settings||{};if(!set.hqRulesAt||!Array.isArray(S.divs)||!S.divs.length)return;
    const has=g('divHasResults'),save=g('saveDivs');if(typeof has!=='function'||typeof save!=='function')return;
    let n=0;const list=S.divs.map(d=>{if(has(d))return d;const w=want(set,d);let x=d,ch=false;
      if((d.format||'cutoff')!==w.format||(d.poomsae||1)!==w.poomsae){x={...x,format:w.format,poomsae:w.poomsae};ch=true;}
      /* 부문에 따로 정한 진행 단계가 본부 설정과 다르면 본부 설정을 따름 */
      if(w.cut&&d.cutMode&&d.cutMode!==w.cut){x={...x,cutMode:null,advN:null};ch=true;}
      else if(w.adv&&d.advN&&Number(d.advN)!==w.adv){x={...x,advN:null};ch=true;}
      if(ch){n++;x={...x,stages:null};}return x;});
    if(n){await save(list);say(`본부 종목 설정에 맞춰 시작 전 부문 ${n}개를 고쳤습니다`);}}
  /* v1.7.27 심판 링크·자리 수 = 이 코트에 실제로 있는 종목의 심판 수 가운데 가장 큰 것
     (안 하는 종목의 기본값 5심 때문에 3심 대회인데 5심 링크가 나오던 것 고침) */
  async function fixJudges(S){const set=S.settings||{};if(!set.hqRulesAt||!Array.isArray(S.divs)||!S.divs.length)return;const tj=set.typeJudges||{};
    const js=[...new Set(S.divs.map(d=>d.type))].map(t=>Number(tj[t])).filter(n=>n>0);if(!js.length)return;const need=Math.max(...js);
    if(Number(set.judges)!==need){const ns={...set,judges:need};await g('saveSettings')(ns);S.settings=ns;say(`심판 수를 이 코트 종목에 맞춰 ${need}심으로 맞췄습니다 (본부 경기 규칙)`);}}
  async function tick(){if(busy||!isAdmin())return;const S=g('S');if(!S)return;if(!S.settings||typeof S.settings!=='object')S.settings={}; /* v1.4.73 새 노트북(대회 설정 아직 없음)도 본부 규칙을 받음 */busy=true;
    try{const j=await (await fetch('/api/rules',{cache:'no-store'})).json();if(!j||!j.at||!j.rules)return;
      const R=typeof j.rules==='string'?JSON.parse(j.rules):j.rules;if(!R)return;
      const set=S.settings,C=R.common||{},ev=R.events||null;
      /* v1.7.12 「코트별 설정」으로 두면 본부 규칙을 보내지 않고 코트에서 직접 정함 (잠금도 풂) */
      if(C.apply==='court'){if(set.hqRulesAt){const ns={...set,hqRulesAt:null};await g('saveSettings')(ns);S.settings=ns;say('📋 본부가 「코트별 설정」으로 바꿨습니다 · 이 코트에서 경기 규칙을 직접 정할 수 있습니다');}return;}
      /* v1.7.27 「받은 때」가 다르면 받음 (노트북 시계가 서로 달라도 본부 규칙을 그대로 따름) */
      /* v1.8.98 규칙 읽는 법이 바뀐 새 판(RV)이면 같은 규칙도 한 번 더 적용 — 예전 판에서 받은 규칙에 「경기 진행 순서」·「전광판 디자인」이 빠져 있던 문제 */
      const RV=2,lk=j.at+'|'+RV;
      if(((set.hqRulesAt||0)!==j.at||(set.hqRulesV||0)!==RV)&&lastAt!==lk){lastAt=lk;const p={hqRulesAt:j.at,hqRulesV:RV};
        if(typeof C.sep==='boolean')p.sepDojang=C.sep;
        if(Number(C.courtNum)>0)p.courtNum=Number(C.courtNum)===2; /* v1.8.15 전광판 코트 이름 A코트/1코트 */
        if(/^(gold|ed|ch|tm|ink|st|classic)$/.test(C.boardTheme||''))Object.assign(p,C.boardTheme==='classic'?{board:'classic'}:{board:'brand',boardTheme:C.boardTheme}); /* v1.8.93 전광판 디자인을 본부에서 모든 코트에 */
        if(Number(C.outPts)>0)p.outPts=Number(C.outPts); /* v1.8.0 장외 감점 (1심 패드) */
        if(C.std==='comm'&&Number(C.commN)>=2)p.commN=Number(C.commN); /* 생활체육 한 조 인원 */
        if(C.std==='comm'&&APPK==='poomsae'&&/^(firsts|redo)$/.test(C.commTie||''))p.commTie=C.commTie; /* v1.8.37 4명 동시 시연 동점 규칙 */
        if(APPK==='poomsae'){const P=R.poomsae||{},T=P.types||{};
          p.typeJudges={};p.typeFormat={};p.typePoom={};p.typeCut={};p.typeAdv={};
          PT.forEach(t=>{const v=T[t]||{};if(v.judges)p.typeJudges[t]=num(v.judges,5);if(v.format)p.typeFormat[t]=TEAM[t]?'cutoff':v.format;
            if(v.poomsae)p.typePoom[t]=TEAM[t]?1:num(v.poomsae,1);if(v.cut)p.typeCut[t]=v.cut;if(v.adv)p.typeAdv[t]=num(v.adv,3);});
          /* 심판 링크·자리 수는 고른 종목 가운데 가장 많은 심판 수 */
          const use=PT.filter(t=>!ev||ev[t]!==false),js=use.map(t=>p.typeJudges[t]).filter(Boolean);
          if(js.length)p.judges=Math.max(...js);else if(P.judges)p.judges=num(P.judges,5);
          const rc=T.recognized||{};if(rc.format)p.format=rc.format;if(rc.poomsae)p.poomsae=num(rc.poomsae,1);if(rc.pdraw)p.pdraw=rc.pdraw;
          const fs=T.freestyle||{},gy=T.gym||{},tm=T.team100||{};
          if(fs.min)p.freeMin=num(fs.min,90);if(fs.max)p.freeMax=num(fs.max,100);if(gy.min)p.gymMin=num(gy.min,110);if(gy.max)p.gymMax=num(gy.max,120);if(tm.max)p.teamMax=num(tm.max,300);p.teamMin=Number(tm.min)||0;
          p.typeSheet={gym:gy.sheet==='wt'?'wt':'hm',team100:tm.sheet==='wt'?'wt':'hm'}; /* v1.4.73 채점 양식: 한마당 / 대회 규정 */
          /* 생활체육 기준: 공인 품새 「예선 2개·결선 1개」 등 단계마다 품새 수 */
          const m=/^([12])-([12])$/.exec(String(rc.pstage||''));p.typePoomStage=C.std==='comm'&&m?{recognized:{pre:+m[1],final:+m[2]}}:{};
          if(Array.isArray(rc.pfix))p.pfix=rc.pfix.filter(r=>r&&r.g&&Array.isArray(r.p)&&r.p.filter(Boolean).length); /* 지정 품새표 (본부) */
          p.typeJView={};PT.forEach(t=>{const v=(T[t]||{}).jView;if(v)p.typeJView[t]=v;});
          if(C.std==='comm'&&m)p.typePoom.recognized=+m[1];else if(C.std==='comm'&&/^[12]$/.test(String(rc.pstage||'')))p.typePoom.recognized=+rc.pstage;}
        else if(APPK==='gyeokpa'){const G=R.gyeokpa||{};['judges','preMin','grpSize','finalN'].forEach(k=>{if(G[k]!=null&&G[k]!=='')p[k]=num(G[k],set[k]);});if(G.jView)p.jView=G.jView;}
        else if(APPK==='kyorugi'){const K=R.kyorugi||{};['refs','roundSec','restSec'].forEach(k=>{if(K[k]!=null&&K[k]!=='')p[k]=num(K[k],set[k]);});if(K.system)p.system=K.system;
          p.order=K.order==='div'?'div':'round';p.winShow=K.winShow==='manual'?'manual':'auto'; /* v1.9.14 승자 표시: 3초 뒤 자동 / 기록원이 누르면 */ /* v1.8.93 경기 진행 순서는 본부(홈페이지) 규칙이 모든 코트에 — 기본 라운드별 */
          /* v1.8.85 홈페이지 「겨루기 학년별 (생활체육)」: 체급 없이 부별·학년·남녀 → n명 1조 토너먼트 (아직 경기 결과가 없을 때만 다시 편성) */
          p.kingMap=K.by==='grade'&&K.king&&typeof K.king==='object'?K.king:null; /* v1.8.86 홈페이지 왕중왕전 묶음표 */
          p.divMap=K.by==='grade'&&K.divMap&&typeof K.divMap==='object'?K.divMap:null; /* v1.8.87 홈페이지 부문 묶음표 (5·6학년 여자 통합 등) */
          const dmCh=JSON.stringify(set.divMap||null)!==JSON.stringify(p.divMap);
          if(K.by==='grade'){const n=Math.min(8,Math.max(2,Number(K.grpN)||4)),cs=g('commSet'),noRes=!Object.keys(S.results||{}).length;
            if((!set.comm||Number(set.commN||4)!==n)&&typeof cs==='function'&&noRes){await cs({comm:true,commN:n});Object.assign(set,{comm:true,commN:n});}}
          if(dmCh)p._redoDiv=true;}
        const redo=p._redoDiv;delete p._redoDiv;const ns={...set,...p};await g('saveSettings')(ns);S.settings=ns;
        if(redo&&APPK==='kyorugi'){if(!Object.keys(S.results||{}).length&&(S.roster||[]).length&&typeof g('regenerateDivs')==='function'){try{await g('regenerateDivs')();say('🧩 홈페이지 부문 묶음표대로 부문을 다시 나눴습니다');}catch(e){}}else if(Object.keys(S.results||{}).length)say('🧩 부문 묶음표가 바뀌었지만 이미 경기 결과가 있어 부문은 그대로 둡니다');}
        /* 대회 기준: 생활체육(4명 1조)·협회·세계연맹 — 바뀌면 부문을 다시 편성 (앱의 「생활체육 대회」 버튼과 같은 동작) */
        if(C.std&&APPK!=='kyorugi'){const wantComm=C.std==='comm',cs=g('commSet');
          if(!!ns.comm!==wantComm&&typeof cs==='function')await cs({comm:wantComm});
          else if(wantComm&&p.commN&&Number(set.commN||4)!==p.commN&&typeof cs==='function')await cs({commN:p.commN}); /* 조 인원이 바뀌면 다시 편성 (점수 들어간 조는 그대로) */
          if(APPK==='poomsae'&&C.std!=='comm'&&(S.settings.ageScheme||'kta')!==C.std){const s2={...S.settings,ageScheme:C.std};await g('saveSettings')(s2);S.settings=s2;try{if((S.roster||[]).length)await g('regenerateDivs')();}catch(e){}}}
        /* v1.8.37 생활체육 품새 경기 방식 (시작한 조는 원래 방식 그대로 잠금) */
        if(APPK==='poomsae'&&C.std==='comm'&&/^(tour|group|group2)$/.test(C.commMode||'')&&(S.settings.commMode||'tour')!==C.commMode){const gm=g('grpSetMode');if(typeof gm==='function')await gm(C.commMode);}
        say('📋 본부에서 정한 종목 설정을 받았습니다 · 아직 시작 전인 부문부터 적용됩니다');}
      if(APPK==='poomsae'){await fixDivs(S);await fixJudges(S);}
    }catch(e){console.warn('rules',e);}finally{busy=false;}}
  setInterval(tick,6000);setTimeout(tick,3000);
  window.KS_RULES={want,tick};
})();
