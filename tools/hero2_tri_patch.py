"""히어로 2: 컷오프 「3종목 합산」 (1라운드 제미타 주먹 지르기 → 2라운드 장애물 달리기 → 3라운드 스피드 발차기).

- 컷오프만 + 개인 히어로 런에서 켭니다. 한 조에 한 명씩, 진행 컴퓨터에서 라운드마다 시작을 누릅니다.
- 라운드마다 같은 부문 전체 1등이 100점: 주먹·발차기는 횟수 비율, 달리기는 「1등 기록 ÷ 내 기록」.
- 합계(300점) 순위, 동점이면 달리기 점수 → 발차기 점수. 메달 금·은·동·동 (4등도 동메달).
- 결승 3라운드(f3) 장치를 그대로 쓰고 라운드 종류만 바꿉니다 (h.f3.tri=true).
    python3 tools/hero2_tri_patch.py docs/hero2/index.html
"""
import sys

P = sys.argv[1]
s = open(P, encoding='utf-8').read()
if 'f3.tri' in s or 'triOn=' in s:
    print('already patched'); sys.exit(0)


def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:120])
    s = s.replace(old, new)


# ---------- 설정 기본값 ----------
rep("f3:false,f3Sec:20,f3BrkSec:20,", "f3:false,f3Sec:20,f3BrkSec:20,tri:false,triPSec:10,triKSec:10,")

# ---------- 글자 ----------
rep("f3Ban:'결승 3라운드',", "f3Ban:'결승 3라운드',"
    "tri:'3종목 합산 (주먹 지르기 · 장애물 달리기 · 스피드 발차기)',"
    "triD:'한 명씩 세 라운드를 이어서 합니다. 진행 컴퓨터에서 라운드마다 시작을 누릅니다. 라운드마다 같은 부문 1등이 100점 — 주먹·발차기는 횟수 비율, 달리기는 「1등 기록 ÷ 내 기록」 비율. 세 라운드 합계(300점 만점) 순위이고, 동점이면 달리기 점수 → 발차기 점수가 높은 아이가 앞섭니다. 메달은 금·은·동·동(4등까지). 진행 중 점수는 임시이고, 부문 마지막 선수가 끝나면 확정됩니다.',"
    "triNo:'경기 종류 「개인 히어로 런」, 경기 방식 「컷오프만」일 때 쓸 수 있습니다.',"
    "triPSec:'1라운드 주먹 지르기 시간(초)',triKSec:'3라운드 발차기 시간(초)',"
    "triBan:'3종목 합산',triR1:'주먹 지르기',triR1D:'{p}초 동안 제미타 센서 주먹 지르기 — 부문 1등 100점, 나머지는 횟수 비율',"
    "triR2:'장애물 달리기',triR2D:'통과 · 점프 · 돌아오기 — 부문 1등 100점, 나머지는 「1등 기록 ÷ 내 기록」 비율',"
    "triR3:'스피드 발차기',triR3D:'{s}초 동안 연속 발차기 — 부문 1등 100점, 나머지는 횟수 비율',"
    "triFin:'3라운드 확정 · 점수 발표',punchBtn:'주먹 +1',punches:'회',"
    "triStand:'3종목 합산 순위',triProv:'임시 순위 · 마지막 선수가 끝나면 확정',triDone:'최종 순위',triWait:'대기',")
rep("f3Ban:'3-round final',", "f3Ban:'3-round final',"
    "tri:'3-event total (punch · obstacle run · speed kicks)',"
    "triD:'One child at a time does three rounds in a row; press Start on the control laptop for each round. Each round the division best gets 100 — punches and kicks in proportion to the count, the run as best time ÷ your time. Ranked by the total (max 300); ties go to the higher run score, then kick score. Medals gold · silver · bronze · bronze (top 4). Scores are provisional until the last child of the division finishes.',"
    "triNo:'Available for Hero Run with Cut-off only.',"
    "triPSec:'Round 1 punch time (sec)',triKSec:'Round 3 kick time (sec)',"
    "triBan:'3-event total',triR1:'Punch',triR1D:'Punch the Zemita sensor for {p} sec — division best 100, others in proportion',"
    "triR2:'Obstacle Run',triR2D:'Crawl · jump · come back — division best 100, others best time ÷ your time',"
    "triR3:'Speed Kicks',triR3D:'Kick for {s} sec — division best 100, others in proportion',"
    "triFin:'Confirm round 3 · show scores',punchBtn:'PUNCH +1',punches:'punches',"
    "triStand:'3-event standings',triProv:'Provisional · final when the last child finishes',triDone:'Final standings',triWait:'waiting',")

# ---------- 핵심 ----------
rep("""function f3Of(h){if(!h)return null;if(h.f3)return h.f3;if(!S.cfg.f3||!f3Race()||h.done||h.time.some(x=>x!=null))return null;
  const r=curRound();if(!r||!isFinalRound(r)||r.heats.indexOf(h)<0)return null;h.f3={st:1,raw:[[],[],[]]};return h.f3}
function f3Now(){const f=f3Of(curHeat());return f&&!f.done?f.st:0}
const kickNow=()=>isBoss()||f3Now()>=2,kTimed=()=>isBoss()||f3Now()>=2,sensNow=()=>isBoss()||f3Now()===2;
const kSec=()=>{const st=f3Now();return Math.max(5,+(st===2?S.cfg.f3Sec:st===3?S.cfg.f3BrkSec:S.cfg.bossSec)||20)};
const F3EV=['f3R1','f3R2','f3R3'];""",
"""/* TRI — 컷오프 3종목 합산: 같은 f3 장치에 라운드 종류만 바꿈 (주먹 → 달리기 → 발차기), 점수 기준은 부문 전체 */
const triOn=()=>!!S.cfg.tri&&f3Race()&&S.mode==='cut';
function f3Of(h){if(!h)return null;if(h.f3)return h.f3;if(!f3Race()||h.done||h.time.some(x=>x!=null))return null;
  const r=curRound();if(!r||r.heats.indexOf(h)<0)return null;
  if(triOn()&&r.kind==='cut'){h.f3={st:1,raw:[[],[],[]],tri:true};return h.f3}
  if(!S.cfg.f3||!isFinalRound(r))return null;h.f3={st:1,raw:[[],[],[]]};return h.f3}
function f3Now(){const f=f3Of(curHeat());return f&&!f.done?f.st:0}
const f3K=f=>f&&f.tri?['punch','run','kick']:['run','kick','brk'];
function f3Kind(){const f=f3Of(curHeat());return f&&!f.done?f3K(f)[f.st-1]:''}
const kickNow=()=>isBoss()||['kick','brk','punch'].includes(f3Kind()),kTimed=kickNow,sensNow=()=>isBoss()||['kick','punch'].includes(f3Kind());
const kSec=()=>{const k=f3Kind(),f=f3Of(curHeat());return Math.max(5,+(k==='punch'?S.cfg.triPSec:k==='kick'?(f&&f.tri?S.cfg.triKSec:S.cfg.f3Sec):k==='brk'?S.cfg.f3BrkSec:S.cfg.bossSec)||(f&&f.tri?10:20))};
const F3EV=['f3R1','f3R2','f3R3'],TRIEV=['triR1','triR2','triR3'],f3EVs=f=>f&&f.tri?TRIEV:F3EV;
const f3DArg=()=>({s:+(S.cfg.tri&&triOn()?S.cfg.triKSec:S.cfg.f3Sec)||20,b:+S.cfg.f3BrkSec||20,p:+S.cfg.triPSec||10});
function triRound(f){return S.rounds.find(r=>r.heats.some(h=>h.f3===f))||curRound()}
function triScores(f){ // 부문(라운드) 전체 기록으로 1등 = 100
  const r=triRound(f),all=[[],[],[]];
  (r?r.heats:[]).forEach(h=>{if(!h.f3||!h.f3.tri)return;[0,1,2].forEach(k=>h.lanes.forEach((p,i)=>{if(p!=null){const x=h.f3.raw[k][i];if(x!=null)all[k].push(x)}}))});
  const runs=all[1].filter(x=>isFinite(x)&&x>0),best=runs.length?Math.min(...runs):0,mx0=all[0].length?Math.max(...all[0]):0,mx2=all[2].length?Math.max(...all[2]):0;
  const sc=[[],[],[]];[0,1,2,3].forEach(i=>{const a=f.raw[0][i],b=f.raw[1][i],c=f.raw[2][i];
    sc[0][i]=a===undefined?null:(a!=null&&mx0>0?100*a/mx0:0);
    sc[1][i]=b===undefined?null:(b!=null&&isFinite(b)&&b>0&&best?100*best/b:0);
    sc[2][i]=c===undefined?null:(c!=null&&mx2>0?100*c/mx2:0)});
  const tot=[0,1,2,3].map(i=>{let s=0,any=false;sc.forEach(r=>{if(r[i]!=null){s+=r[i];any=true}});return any?Math.round(s*10)/10:null});
  return{sc,tot}}
function triAll(r){const out=[];(r?r.heats:[]).forEach((h,hi)=>h.lanes.forEach((pid,i)=>{if(pid==null)return;const f=h.f3&&h.f3.tri?h.f3:null,X=f?triScores(f):null;
  out.push({pid,i,hi,h,f,cur:hi===S.cur.h&&r===curRound(),done:!!(f&&f.done),tot:X?X.tot[i]:null,sc:X?X.sc.map(q=>q[i]):[null,null,null],raw:f?f.raw.map(q=>q[i]):[undefined,undefined,undefined]})}));
  const cmp=(a,b)=>((b.tot??-1)-(a.tot??-1))||((b.sc[1]??-1)-(a.sc[1]??-1))||((b.sc[2]??-1)-(a.sc[2]??-1));
  return out.sort((a,b)=>(a.tot==null)-(b.tot==null)||cmp(a,b)||a.hi-b.hi)}
function triRecalc(r){const L=triAll(r).filter(x=>x.done);
  L.forEach(x=>{const h=x.h;if(x.tot==null){h.dnf[x.i]=true;h.time[x.i]=null;return}h.dnf[x.i]=false;
    const tb=L.filter(y=>y!==x&&y.tot===x.tot&&(((y.sc[1]??-1)-(x.sc[1]??-1))||((y.sc[2]??-1)-(x.sc[2]??-1)))>0).length;
    h.time[x.i]=-(1e9+Math.round(x.tot*10)*100+tb*10);if(x.f)x.f.tot=triScores(x.f).tot})}""")

rep("function f3Scores(f){const I=[0,1,2,3],sc=[[],[],[]];", "function f3Scores(f){if(f&&f.tri)return triScores(f);const I=[0,1,2,3],sc=[[],[],[]];")
rep("function f3Cmp(X,a,b){return((X.tot[b]??-1)-(X.tot[a]??-1))||((X.sc[2][b]??-1)-(X.sc[2][a]??-1))||((X.sc[1][b]??-1)-(X.sc[1][a]??-1))}",
    "function f3Cmp(X,a,b,tri){return((X.tot[b]??-1)-(X.tot[a]??-1))||(tri?((X.sc[1][b]??-1)-(X.sc[1][a]??-1))||((X.sc[2][b]??-1)-(X.sc[2][a]??-1)):((X.sc[2][b]??-1)-(X.sc[2][a]??-1))||((X.sc[1][b]??-1)-(X.sc[1][a]??-1)))}")
rep("  .sort((a,b)=>f3Cmp(X,a.i,b.i)||a.i-b.i)}", "  .sort((a,b)=>f3Cmp(X,a.i,b.i,f.tri)||a.i-b.i)}")
rep("[0,1,2,3].forEach(i=>{if(h.lanes[i]==null)return;f.raw[k][i]=h.dnf[i]?null:(k===0?(h.time[i]!=null?total(h,i):null):((h.kicks||[])[i]||0))});",
    "[0,1,2,3].forEach(i=>{if(h.lanes[i]==null)return;f.raw[k][i]=h.dnf[i]?null:(f3K(f)[k]==='run'?(h.time[i]!=null?total(h,i):null):((h.kicks||[])[i]||0))});")
rep("  const X=f3Scores(f);f.done=true;f.tot=X.tot;", "  if(f.tri){f.done=true;triRecalc(triRound(f));return false}\n  const X=f3Scores(f);f.done=true;f.tot=X.tot;")
rep("const f3U=(r,v)=>v==null?t('dnf'):r===0?", "const f3U=(r,v,f)=>(r=typeof r==='number'?f3K(f)[r]:r,v==null?t('dnf'):r==='run'?")
rep(":v+(r===1?(S.lang==='en'?' kicks':'회'):(S.lang==='en'?' boards':'장'));", ":v+(r==='brk'?(S.lang==='en'?' boards':'장'):r==='punch'?(S.lang==='en'?' punches':'회'):(S.lang==='en'?' kicks':'회')));")
assert "fmt(v)+(S.lang==='en'?'s':'초'):v+(r==='brk'" in s

# 단위 · 마감 효과
rep("const kU=n=>f3Now()===3?", "const kU=n=>f3Kind()==='brk'?")
rep("if(f3Now()!==3)fx('timeup');", "if(f3Kind()!=='brk')fx('timeup');")

# 한 명씩 조 편성
rep("    else rounds.push({kind:'cut',heats:makeHeats(ids,false)});}",
    "    else rounds.push({kind:'cut',heats:triOn()?ids.map(id=>newHeat([id])):makeHeats(ids,false)});}")

# 순위 표시: 한 명 조라서 「1등」 메달이 붙지 않게
rep("function placeOf(h,i){if(h.pair){", "function placeOf(h,i){if(h.f3&&h.f3.tri)return null;if(h.pair){")

# 확정 흐름: 우승 화면 금·은·동·동, 조마다 결과 대신 순위표
rep("if(r.kind==='cut'&&S.mode==='cut'){const e=entries(r).filter(x=>isFinite(x.tot));S.champ={order:e.map(x=>x.pid),lanes:e.map(x=>x.lane),times:e.map(x=>x.tot)};champ=true}",
    "if(r.kind==='cut'&&S.mode==='cut'){const e=entries(r).filter(x=>isFinite(x.tot));S.champ={order:e.map(x=>x.pid),lanes:e.map(x=>x.lane),times:e.map(x=>x.tot),bb:!!(h.f3&&h.f3.tri)};champ=true}")
rep("  S.board='heatres';\n  afterMedal();", "  S.board=h.f3&&h.f3.tri?'standings':'heatres';\n  afterMedal();")
rep("const pl=o.indexOf(i)+1;\n    let pts=", "const pl=h.f3&&h.f3.tri?0:o.indexOf(i)+1;\n    let pts=")
rep("  const list=c.order.slice(0,4).map((pid,k)=>({pid,lane:c.lanes[k]??k,tot:c.times[k],pen:0}));\n  return`<div class=\"champwrap\"><div class=\"champtitle\">🏆 ${stt(()=>t('champion'))}</div><div></div>${podiumRow(list)}</div>`;",
    "  const list=c.order.slice(0,4).map((pid,k)=>({pid,lane:c.lanes[k]??k,tot:c.times[k],pen:0}));\n  return`<div class=\"champwrap\"><div class=\"champtitle\">🏆 ${stt(()=>t('champion'))}</div><div></div>${podiumRow(list,c.bb)}</div>`;")
rep("function podiumRow(list){", "function podiumRow(list,bb){const plc=k=>bb&&k===3?3:k+1;")
rep("<span class=\"pm\">${medalSvg(k+1)}</span><span>${esc(t('placeW',{n:k+1}))}</span>", "<span class=\"pm\">${medalSvg(plc(k))}</span><span>${esc(t('placeW',{n:plc(k)}))}</span>")

# ---------- 설정 화면 ----------
rep("""<p class="note">${esc(t(f3Race()&&S.mode!=='cut'?'f3D':'f3No'))}</p>""",
    """<p class="note">${esc(t(f3Race()&&S.mode!=='cut'?'f3D':'f3No'))}</p>
    <label class="chk" style="margin-top:10px"><input type="checkbox" id="tri" data-in="cfg.tri" ${S.cfg.tri?'checked':''} ${f3Race()&&S.mode==='cut'?'':'disabled'}>🥇 ${esc(t('tri'))}</label><p class="note">${esc(t(f3Race()&&S.mode==='cut'?'triD':'triNo'))}</p>
    ${triOn()?`<label class="f" style="width:13rem">${esc(t('triPSec'))}<input type="number" id="triPSec" min="5" max="60" data-in="cfg.triPSec" value="${+S.cfg.triPSec||10}"></label><label class="f" style="width:13rem">${esc(t('triKSec'))}<input type="number" id="triKSec" min="5" max="60" data-in="cfg.triKSec" value="${+S.cfg.triKSec||10}"></label>`:''}""")
rep("if((k==='mode'||k==='cfg.sepT'||k==='cfg.grpN'||k==='cfg.grpKO')&&R.phase==='idle'&&!commAnyRes()&&(S.roster||[]).length)",
    "if((k==='mode'||k==='cfg.sepT'||k==='cfg.grpN'||k==='cfg.grpKO'||k==='cfg.tri'&&!anyResults())&&R.phase==='idle'&&!commAnyRes()&&(S.roster||[]).length)")

# ---------- 진행 화면 ----------
rep("const f3=f3Of(h);if(f3&&!f3.done)banner=`<div class=\"banner f3ban\">🏆 <b>${esc(t('f3Ban'))}</b> · ${esc(t('f3RoundN',{n:f3.st}))} ${esc(t(F3EV[f3.st-1]))} — ${esc(t(F3EV[f3.st-1]+'D',{s:+S.cfg.f3Sec||20,b:+S.cfg.f3BrkSec||20}))}",
    "const f3=f3Of(h);if(f3&&!f3.done)banner=`<div class=\"banner f3ban\">${f3.tri?'🥇':'🏆'} <b>${esc(t(f3.tri?'triBan':'f3Ban'))}</b> · ${esc(t('f3RoundN',{n:f3.st}))} ${esc(t(f3EVs(f3)[f3.st-1]))} — ${esc(t(f3EVs(f3)[f3.st-1]+'D',f3DArg()))}")
rep("${f3Now()===3&&R.phase==='running'?`<button class=\"btn red\" data-act=\"f3End\">", "${f3Kind()==='brk'&&R.phase==='running'?`<button class=\"btn red\" data-act=\"f3End\">")
rep("${esc(f3Now()?(f3Now()<3?t('f3Next',{n:f3Now()}):t('f3Fin')):t('confirm'))}", "${esc(f3Now()?(f3Now()<3?t('f3Next',{n:f3Now()}):t(f3Of(h).tri?'triFin':'f3Fin')):t('confirm'))}")
rep("case'f3End':if(f3Now()===3)endBoss();break;", "case'f3End':if(f3Kind()==='brk')endBoss();break;")
rep("aria-label=\"${esc(t(f3Now()===3?'boards':'kicks'))}\"><span class=\"kunit\">${esc(t(f3Now()===3?'boards':'kicks'))}</span>",
    "aria-label=\"${esc(t(f3Kind()==='brk'?'boards':'kicks'))}\"><span class=\"kunit\">${esc(t(f3Kind()==='brk'?'boards':'kicks'))}</span>")
rep("${f3Now()===3?'🧱 '+esc(t('brkBtn')):'👊 '+esc(t('kickBtn'))}", "${f3Kind()==='brk'?'🧱 '+esc(t('brkBtn')):f3Kind()==='punch'?'👊 '+esc(t('punchBtn')):'🦶 '+esc(t('kickBtn'))}")

# ---------- 전광판 ----------
rep("  else if(S.board==='f3res'&&h&&f3Of(h))body=boardF3Res(h);", "  else if(S.board==='f3res'&&h&&f3Of(h))body=f3Of(h).tri?boardTriStand():boardF3Res(h);")
rep("  else if(S.board==='standings')body=boardStand();", "  else if(S.board==='standings')body=curRound()&&curRound().kind==='cut'&&curRound().heats.some(x=>x.f3&&x.f3.tri)?boardTriStand():boardStand();")
rep("function f3Strip(){const f=f3Of(curHeat());if(!f)return'';const n=f.st;return`<div class=\"f3strip\"><b>${esc(inLang('en',()=>t('f3RoundN',{n})).toUpperCase())} / 3</b><span>${stt(()=>t(F3EV[n-1]))}</span></div>`}",
    "function f3Strip(){const f=f3Of(curHeat());if(!f)return'';const n=f.st;return`<div class=\"f3strip\"><b>${esc(inLang('en',()=>t('f3RoundN',{n})).toUpperCase())} / 3</b><span>${stt(()=>t(f3EVs(f)[n-1]))}</span></div>`}")
rep("""function boardF3Intro(h){const f=f3Of(h),n=f.st,rk=f3Rank(h);
  const ev=bil(()=>t(F3EV[n-1])),ds=bil(()=>t(F3EV[n-1]+'D',{s:+S.cfg.f3Sec||20,b:+S.cfg.f3BrkSec||20}));
  return`<div class="f3wrap f3in"><div class="f3kick">${stt(()=>t('final'))}</div>
   <div class="f3steps">${[1,2,3].map(k=>`<span class="${k<n?'d':k===n?'c':''}"><i>${k}</i>${esc(inLang('en',()=>t(F3EV[k-1])).toUpperCase())}</span>`).join('<em></em>')}</div>
   <div class="f3main"><div class="f3ic">${f3Icon(n)}</div>""",
"""function boardF3Intro(h){const f=f3Of(h),n=f.st,rk=f3Rank(h),EV=f3EVs(f);
  const ev=bil(()=>t(EV[n-1])),ds=bil(()=>t(EV[n-1]+'D',f3DArg()));
  return`<div class="f3wrap f3in"><div class="f3kick">${stt(()=>t(f.tri?'triBan':'final'))}</div>
   <div class="f3steps">${[1,2,3].map(k=>`<span class="${k<n?'d':k===n?'c':''}"><i>${k}</i>${esc(inLang('en',()=>t(EV[k-1])).toUpperCase())}</span>`).join('<em></em>')}</div>
   <div class="f3main"><div class="f3ic">${f3Icon(f3K(f)[n-1])}</div>""")
rep("   ${n>1?`<div class=\"f3lead\">${stt(()=>n===3?t('f3Lead'):t('f3ResN',{n:1}))}</div>`:''}",
    "   ${n>1&&!f.tri?`<div class=\"f3lead\">${stt(()=>n===3?t('f3Lead'):t('f3ResN',{n:1}))}</div>`:''}")
rep("<div class=\"f3c ${n>1&&k===0?'top':''}\" style=\"--c:var(${HEROES[x.i].v});--d:${k*140}ms\">${n>1?`<span class=\"f3pos\">${k+1}</span>`:''}",
    "<div class=\"f3c ${n>1&&k===0&&!f.tri?'top':''}\" style=\"--c:var(${HEROES[x.i].v});--d:${k*140}ms\">${n>1&&!f.tri?`<span class=\"f3pos\">${k+1}</span>`:''}")
rep("function boardF3Res(h){const f=f3Of(h),dn=f.done?3:f.st-1,rk=f3Rank(h);", "function boardF3Res(h){const f=f3Of(h),dn=f.done?3:f.st-1,rk=f3Rank(h),EV=f3EVs(f);")
rep("${[1,2,3].map(k=>`<span class=\"${k===dn?'cur':''}\">R${k}<small>${esc(t(F3EV[k-1]))}</small></span>`).join('')}",
    "${[1,2,3].map(k=>`<span class=\"${k===dn?'cur':''}\">R${k}<small>${esc(t(EV[k-1]))}</small></span>`).join('')}")
rep("<small>${esc(f3U(r,x.raw[r]))}</small>", "<small>${esc(f3U(r,x.raw[r],f))}</small>")

# 아이콘: 종류로
rep("function f3Icon(n){const a=", "function f3Icon(n){if(typeof n==='string')n={run:1,kick:2,brk:3,punch:4}[n]||1;const a=")
rep("  if(n===2)return`<svg viewBox=\"0 0 120 80\" ${a}>",
    "  if(n===4)return`<svg viewBox=\"0 0 120 80\" ${a}><circle cx=\"30\" cy=\"16\" r=\"7\"/><path d=\"M30 24v24l-8 24M30 48l8 24M30 32l26 0M30 36l-12 10\"/><rect x=\"56\" y=\"26\" width=\"12\" height=\"12\" rx=\"3\"/><path d=\"M80 22a20 20 0 0 1 0 20M90 16a30 30 0 0 1 0 32M100 10a40 40 0 0 1 0 44\" opacity=\".6\"/></svg>`;\n  if(n===2)return`<svg viewBox=\"0 0 120 80\" ${a}>")

# 3종목 순위표 (부문 전체)
rep("function boardF3Res(h){", r"""function boardTriStand(){const r=curRound();if(!r)return`<div class="empty">${esc(t('noDraw'))}</div>`;
  const L=triAll(r),n=L.length,fin=roundDone(r),sc=Math.min(1,10/Math.max(10,n+1)),EV=TRIEV;let rk=0;
  const kinds=['punch','run','kick'];
  return`<div class="f3wrap f3rs tristand" style="--u:calc(min(1vw,1.7778vh)*${sc.toFixed(3)})"><div class="f3kick">${stt(()=>t('triBan'))}</div><div class="f3title">${stt(()=>t(fin?'triDone':'triStand'))}<small>${fin?'':esc(t('triProv'))}</small></div>
   <div class="f3tbl"><div class="f3row f3hd"><span></span><span></span>${[1,2,3].map(k=>`<span>R${k}<small>${esc(t(EV[k-1]))}</small></span>`).join('')}<span class="f3t">${stt(()=>t('f3Tot'))}</span></div>
   ${L.map((x,k)=>{const p=P(x.pid)||{},has=x.tot!=null;if(has)rk=k+1;const pl=fin&&has&&k<4?(k===3?3:k+1):0;
     return`<div class="f3row ${x.cur&&!fin?'lead':''} ${pl===1?'lead':''}" style="--c:var(${HEROES[x.i].v});--w:${((x.tot||0)/3).toFixed(1)}%;--d:${Math.min(k,20)*60}ms;${has||x.cur?'':'opacity:.55'}"><span class="f3pos">${pl?`<span style="display:inline-block;width:calc(3*var(--u));height:calc(3.8*var(--u))">${medalSvg(pl)}</span>`:has?k+1:'·'}</span><span class="f3nm">${emSvg(x.i,30)}<b>${esc(pn(p))}</b><small style="margin-left:.6em;color:rgba(255,255,255,.6)">${esc(p.team||'')}</small></span>${[0,1,2].map(q=>`<span class="f3v">${x.sc[q]==null?`<i>${x.cur?'…':'—'}</i>`:`<b>${x.sc[q].toFixed(1)}</b><small>${esc(f3U(kinds[q],x.raw[q]))}</small>`}</span>`).join('')}<span class="f3t"><b>${has?x.tot.toFixed(1):'—'}</b><i class="f3bar"></i></span></div>`}).join('')}</div></div>`}
function boardF3Res(h){""")

# 결과 복사
rep("    if(r.kind==='cut'){entries(r).forEach(",
    "    if(r.kind==='cut'&&r.heats.some(h=>h.f3&&h.f3.tri)){const fin=roundDone(r);lines.push(['순위','이름','소속','주먹','점수','달리기','점수','발차기','점수','합계'].join('\\t'));triAll(r).forEach((x,ix)=>{const p=P(x.pid)||{},has=x.tot!=null;lines.push(`${has?ix+1:'-'}${fin&&has&&ix<4?' '+['금','은','동','동'][ix]:''}\\t${p.name}\\t${p.team}\\t${x.raw[0]==null?'':x.raw[0]}\\t${x.sc[0]==null?'':x.sc[0].toFixed(1)}\\t${x.raw[1]==null?'':fmt(x.raw[1])}\\t${x.sc[1]==null?'':x.sc[1].toFixed(1)}\\t${x.raw[2]==null?'':x.raw[2]}\\t${x.sc[2]==null?'':x.sc[2].toFixed(1)}\\t${has?x.tot.toFixed(1):''}`)})}\n    else if(r.kind==='cut'){entries(r).forEach(")

# 라이브 전광판: 한 명 조는 그 레인만 크게
rep("function boardLive(h){\n  const occ=[0,1,2,3];", "function boardLive(h){\n  const occ=h.f3&&h.f3.tri?[0,1,2,3].filter(i=>h.lanes[i]!=null):[0,1,2,3];")

open(P, 'w', encoding='utf-8').write(s)
print('ok')
