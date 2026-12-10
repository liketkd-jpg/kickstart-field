"""히어로 2: 지도진 회의(12/10) 방식
1) 발차기 카운트다운 도착 (cfg.kcd · cfg.kcdN): 출발 → 달리기 → 격파 → 달리기 → 마지막 센서 발차기 N회. 숫자가 N에서 거꾸로 줄어 0이 되면 그 레인 시계가 멈춤(도착).
2) 한 판씩 (cfg.one): 1:1 경기(조 안 첫 판 · 왕중왕전 · 전체 토너먼트)를 레인 1·2에서 한 판씩 — 센서 2개용.
3) 패자 부활전 (cfg.rep = 진출 인원, 생활체육 + 조 안 전체 토너먼트): 조 1등은 왕중왕전으로, 나머지는 부문별 컷오프(한 명씩)로 상위 N명이 왕중왕전에 함께 올라감.
   왕중왕전 대진은 조 1등 + 부활 N명을 모두 무작위 추첨(부전승 포함).
    python3 tools/hero2_rep_kcd_patch.py docs/hero2/index.html
"""
import sys

P = sys.argv[1]
s = open(P, encoding='utf-8').read()
if 'kcdNow' in s:
    print('already patched'); sys.exit(0)


def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)


rep("tri:false,triPSec:10,triKSec:10,", "tri:false,triPSec:10,triKSec:10,kcd:false,kcdN:10,one:false,rep:0,")

rep("triRank:'지금 {n}위 / {m}명',", "triRank:'지금 {n}위 / {m}명',"
    "kcd:'🦶 발차기 카운트다운 도착',kcdD:'출발 → 달리기 → 격파 → 다시 달리기 → 마지막에 센서 발차기. 숫자가 정한 횟수에서 10, 9, 8 … 거꾸로 줄어 0이 되면 그 레인 시계가 멈추고 기록이 됩니다. 걸린 시간이 짧은 순서로 순위를 정합니다. 레인마다 센서 하나(1레인 · 2레인)가 필요합니다.',"
    "kcdN:'발차기 횟수',kcdNo:'경기 종류 「개인 히어로 런」에서 쓸 수 있습니다 (3종목 합산과는 함께 쓰지 않습니다).',kcdLeft:'남은 발차기',kcdK:'발차기 +1',"
    "one:'1:1 경기를 한 판씩 (레인 1 · 2)',oneD:'센서가 2개일 때 켜 두세요. 조 안 첫 판 · 왕중왕전 · 전체 토너먼트에서 두 판을 함께 뛰지 않고 레인 1 · 2에서 한 판씩 뜁니다.',"
    "repN:'패자 부활전 (컷오프) → 왕중왕전 진출',repN0:'하지 않음',repNn:'{n}명 진출',repND:'조 1등은 왕중왕전으로 바로 가고, 2 · 3 · 4등은 부문마다 컷오프(한 명씩)로 다시 뛰어 기록 순서 상위 인원이 왕중왕전에 함께 올라갑니다. 왕중왕전 대진은 모두 함께 무작위 추첨합니다. 「조 안 진행 방식 → 전체 토너먼트」와 함께 씁니다.',"
    "repRound:'패자 부활전',repGrpDone:'조 경기가 모두 끝났습니다. 조 1등 {n}명은 왕중왕전으로, 나머지는 패자 부활전(컷오프)을 합니다.',repGo:'패자 부활전 시작',"
    "repDone:'패자 부활전이 끝났습니다. 상위 {r}명 + 조 1등 {n}명 = {t}명이 왕중왕전에 나갑니다.',repIn:'왕중왕전 진출',")
rep("triRank:'Now #{n} of {m}',", "triRank:'Now #{n} of {m}',"
    "kcd:'🦶 Kick countdown finish',kcdD:'Start → run → break the board → run back → kick the sensor. The number counts down from the set count; at 0 that lane’s clock stops. Fastest time wins. Each lane needs its own sensor (lanes 1 and 2).',"
    "kcdN:'Kick count',kcdNo:'Available for Hero Run (not together with the 3-event total).',kcdLeft:'kicks left',kcdK:'KICK +1',"
    "one:'Run 1-vs-1 matches one at a time (lanes 1 · 2)',oneD:'Turn on with 2 sensors. Group round 1, the Champions round and Knockout run one match at a time on lanes 1 and 2.',"
    "repN:'Second-chance cut-off → Champions spots',repN0:'Off',repNn:'{n} advance',repND:'Group winners go straight to the Champions round; everyone else runs a cut-off (one at a time) per division and the fastest join the Champions round. The Champions bracket is drawn at random. Use with “Inside each group → Knockout”.',"
    "repRound:'Second chance',repGrpDone:'All groups are done. {n} group winners go to the Champions round; the rest run the second-chance cut-off.',repGo:'Start second chance',"
    "repDone:'Second chance done. Top {r} + {n} group winners = {t} in the Champions round.',repIn:'To Champions',")

# ---------- 1) 카운트다운 ----------
rep("const kickNow=()=>isBoss()||['kick','brk','punch'].includes(f3Kind()),kTimed=kickNow,sensNow=()=>isBoss()||['kick','punch'].includes(f3Kind());",
    "const kickNow=()=>isBoss()||['kick','brk','punch'].includes(f3Kind()),kTimed=kickNow;\n"
    "const kcdOn=()=>!!S.cfg.kcd&&f3Race()&&!triOn(),kcdNow=()=>kcdOn()&&!isBoss()&&!f3Of(curHeat()),kcdN=()=>Math.max(1,Math.min(99,parseInt(S.cfg.kcdN)||10));\n"
    "const sensNow=()=>isBoss()||['kick','punch'].includes(f3Kind())||kcdNow();")
rep("  if(!isBoss()){if(d>0)sfx('kick',i);commit();if(d>0)fx('hit',{lane:i,n:h.kicks[i]});return}",
    "  if(kcdNow()){if(h.time[i]!=null)return;if(d>0)sfx('kick',i);if(h.kicks[i]>=kcdN()&&R.phase==='running'){h.kicks[i]=kcdN();laneHit(i,Date.now()-R.start);return}commit();if(d>0)fx('hit',{lane:i,n:Math.max(0,kcdN()-h.kicks[i])});return}\n"
    "  if(!isBoss()){if(d>0)sfx('kick',i);commit();if(d>0)fx('hit',{lane:i,n:h.kicks[i]});return}")
# 전광판 레인: 남은 발차기
rep("      <div class=\"bpen\">${pens}${f3Chip(h,i)}</div></div>`;",
    "      <div class=\"bpen\">${pens}${f3Chip(h,i)}${kcdNow()&&tm==null&&!dnf?`<span class=\"kcdchip ${kcdN()-kk<=3?'low':''}\">🦶 <b>${Math.max(0,kcdN()-kk)}</b></span>`:''}</div></div>`;")
# 운영 화면 레인: 남은 발차기 + 수동 +1
rep("    ${kickNow()?'':`<div class=\"pens\">",
    "    ${kcdNow()?`<div class=\"kcdrow\"><span>🦶 ${esc(t('kcdLeft'))} <b>${Math.max(0,kcdN()-((h.kicks||[])[i]||0))}</b></span><button class=\"btn\" data-act=\"kcdK\" data-v=\"${i}\" ${R.phase!=='running'||tm!=null||dnf||h.done?'disabled':''}>${esc(t('kcdK'))}</button></div>`:''}\n    ${kickNow()?'':`<div class=\"pens\">")
rep("    case'nextRound':nextRound();break;", "    case'nextRound':nextRound();break;\n    case'kcdK':kick(+v,1);break;")

# ---------- 2) 한 판씩 ----------
rep("  groups.forEach((g,gi)=>{if(g.length<3)return;const h=newHeat(g.length===4?g:[g[0],g[1],null,null]);h.pair=true;h.gs=true;h.g=gi;if(g.length===3)h.bye=g[2];heats.push(h)});",
    "  groups.forEach((g,gi)=>{if(g.length<3)return;\n"
    "    if(S.cfg.one&&g.length===4){[[g[0],g[1]],[g[2],g[3]]].forEach(pr=>{const h=newHeat([pr[0],pr[1],null,null]);h.pair=true;h.gs=true;h.g=gi;heats.push(h)});return}\n"
    "    const h=newHeat(g.length===4?g:[g[0],g[1],null,null]);h.pair=true;h.gs=true;h.g=gi;if(g.length===3)h.bye=g[2];heats.push(h)});")
rep("function gkoFinalists(r,gi){const g=r.groups[gi];if(g.length<3)return g.slice();const h=r.heats.find(x=>x.g===gi);if(!h)return g.slice();\n"
    "  const w=[0,2].filter(i=>h.lanes[i]!=null).map(i=>h.lanes[i+1]==null||pairWin(h,i)?h.lanes[i]:h.lanes[i+1]);if(h.bye!=null)w.push(h.bye);return w}\n"
    "function gkoLosers(r,gi){const h=r&&r.heats.find(x=>x.g===gi);if(!h)return[];return[0,2].filter(i=>h.lanes[i]!=null&&h.lanes[i+1]!=null).map(i=>pairWin(h,i)?h.lanes[i+1]:h.lanes[i])}",
    "function gkoFinalists(r,gi){const g=r.groups[gi];if(g.length<3)return g.slice();const H=r.heats.filter(x=>x.g===gi);if(!H.length)return g.slice();const w=[];\n"
    "  H.forEach(h=>{[0,2].filter(i=>h.lanes[i]!=null).forEach(i=>w.push(h.lanes[i+1]==null||pairWin(h,i)?h.lanes[i]:h.lanes[i+1]));if(h.bye!=null)w.push(h.bye)});return w}\n"
    "function gkoLosers(r,gi){const H=r?r.heats.filter(x=>x.g===gi):[];const out=[];H.forEach(h=>[0,2].filter(i=>h.lanes[i]!=null&&h.lanes[i+1]!=null).forEach(i=>out.push(pairWin(h,i)?h.lanes[i+1]:h.lanes[i])));return out}")
rep("  for(let i=0;i<real.length;i+=2){const A=matches[real[i]],B=i+1<real.length?matches[real[i+1]]:null;",
    "  const step=S.cfg.one?1:2;\n  for(let i=0;i<real.length;i+=step){const A=matches[real[i]],B=step>1&&i+1<real.length?matches[real[i+1]]:null;")
rep("const h=newHeat([A.a,A.b,B?B.a:null,B?B.b:null]);h.pair=true;h.mi=[real[i],B?real[i+1]:null];heats.push(h)}",
    "const h=newHeat([A.a,A.b,B?B.a:null,B?B.b:null]);h.pair=true;h.mi=[real[i],B?real[i+1]:null];heats.push(h)}")

# ---------- 3) 패자 부활전 ----------
rep("function kokDraw(){", """/* REP — 패자 부활전: 조 1등이 아닌 아이들이 부문마다 한 명씩 컷오프, 기록 상위 repN 명이 왕중왕전에 함께 */
const repN=()=>Math.max(0,Math.min(16,parseInt(S.cfg.rep)||0)),repOn=()=>gKO()&&repN()>0;
function repNeeded(rounds=S.rounds){const g=rounds.find(r=>r.kind==='grp');return repOn()&&!!g&&g.heats.length>1&&!rounds.some(r=>r.kind==='rep')}
function repMake(){const g=S.rounds.find(r=>r.kind==='grp');if(!g||!roundDone(g)||!repNeeded())return;
  const W=new Set(grpWinners(g)),sem=S.rounds.find(r=>r.kind==='gsemi');
  const order=sem?sem.groups.flat():g.heats.flatMap(h=>h.lanes.filter(x=>x!=null));
  const ids=[...order,...(S.players||[]).map(p=>p.id)].filter((id,k,a)=>a.indexOf(id)===k&&!W.has(id));if(!ids.length){kokDraw();return}
  const heats=ids.map(id=>{const h=newHeat([id]);h.rep=true;return h});
  S.rounds.push({kind:'rep',heats});clearFlow();S.cur={r:S.rounds.length-1,h:0};S.board='standings';R={phase:'idle',count:0,start:0,go:0};commit();sfx('whoosh')}
function repTop(r){return entries(r).filter(x=>x.tot!=null&&isFinite(x.tot)&&!x.dnf).slice(0,repN()).map(x=>x.pid)}
function kokDraw(){""")
rep("  else{const g=S.rounds.find(r=>r.kind==='grp');if(!g||!roundDone(g)||kokStarted())return;W=grpWinners(g)}",
    "  else{const g=S.rounds.find(r=>r.kind==='grp');if(!g||!roundDone(g)||kokStarted())return;W=grpWinners(g);\n"
    "    if(repOn()&&g.heats.length>1){const rp=S.rounds.find(r=>r.kind==='rep');if(!rp||!roundDone(rp))return;W=W.concat(repTop(rp).filter(x=>!W.includes(x)))}}")
rep("  if(r.kind==='grp'){kokDraw();return}", "  if(r.kind==='grp'){if(repNeeded())repMake();else kokDraw();return}\n  if(r.kind==='rep'){kokDraw();return}")
rep("if(r.kind==='gsemi')return t('gkoSemi');", "if(r.kind==='gsemi')return t('gkoSemi');if(r.kind==='rep')return t('repRound');")
# 진행 예상(남은 단계)
rep("  if(last.kind==='gsemi'){const n=last.groups.length;out.push({n,heats:n,final:n<2,gfin:true});if(n<2)return out;let B=2;while(B<n)B*=2;for(let z=B;z>=2;z/=2)out.push({n:z,heats:Math.ceil(z/4),final:z===2,kok:true});return out}\n"
    "  if(last.kind==='grp'){const n=last.heats.length;if(n<2)return out;let B=2;while(B<n)B*=2;for(let z=B;z>=2;z/=2)out.push({n:z,heats:Math.ceil(z/4),final:z===2,kok:true});return out}\n"
    "  if(last.kind==='kok'){for(let z=last.size/2;z>=2;z/=2)out.push({n:z,heats:Math.ceil(z/4),final:z===2,kok:true});return out}",
    "  const PH=S.cfg.one?2:4,kokSt=n=>{let B=2;while(B<n)B*=2;for(let z=B;z>=2;z/=2)out.push({n:z,heats:Math.ceil(z/PH),final:z===2,kok:true})};\n"
    "  const repSt=(n,np)=>{if(repOn()&&n>1){out.push({n:Math.max(0,np-n),heats:Math.max(0,np-n),rep:true});return n+repN()}return n};\n"
    "  if(last.kind==='gsemi'){const n=last.groups.length;out.push({n,heats:n,final:n<2,gfin:true});if(n<2)return out;kokSt(repSt(n,players.length));return out}\n"
    "  if(last.kind==='grp'){const n=last.heats.length;if(n<2)return out;kokSt(rounds.some(r=>r.kind==='rep')?n+repN():repSt(n,players.length));return out}\n"
    "  if(last.kind==='rep'){const g=rounds.find(r=>r.kind==='grp');kokSt((g?g.heats.length:0)+repN());return out}\n"
    "  if(last.kind==='kok'){for(let z=last.size/2;z>=2;z/=2)out.push({n:z,heats:Math.ceil(z/PH),final:z===2,kok:true});return out}")
# 한 명 조: 메달 · 경험치 · 결과 화면
rep("function placeOf(h,i){if(h.f3&&h.f3.tri)return null;", "function placeOf(h,i){if(h.f3&&h.f3.tri||h.rep)return null;")
rep("  S.board=h.f3&&h.f3.tri?'standings':'heatres';", "  S.board=h.f3&&h.f3.tri||h.rep?'standings':'heatres';")
rep("const pl=h.f3&&h.f3.tri?0:o.indexOf(i)+1;", "const pl=h.f3&&h.f3.tri||h.rep?0:o.indexOf(i)+1;")
rep("  const cut=r.kind==='cut'&&S.mode==='both'?Math.min(S.advN,e.length):0;", "  const cut=r.kind==='cut'&&S.mode==='both'?Math.min(S.advN,e.length):r.kind==='rep'?Math.min(repN(),e.length):0;")
# 진행 화면 띠
rep("  else if(isComm()&&r&&r.kind==='grp'&&roundDone(r)&&!S.champ&&r.heats.length>1)banner=",
    "  else if(isComm()&&r&&r.kind==='grp'&&roundDone(r)&&!S.champ&&r.heats.length>1&&repNeeded())banner=`<div class=\"banner\">${esc(t('repGrpDone',{n:r.heats.length}))} <button class=\"btn red\" data-act=\"nextRound\">${esc(t('repGo'))} →</button><button class=\"btn\" data-act=\"screen\" data-v=\"bracket\">${esc(t('sBracket'))}</button></div>`;\n"
    "  else if(isComm()&&r&&r.kind==='rep'&&roundDone(r)&&!S.rounds.some(x=>x.kind==='kok')){const g=S.rounds.find(x=>x.kind==='grp'),n=g?g.heats.length:0,k=repTop(r).length;banner=`<div class=\"banner\">${esc(t('repDone',{r:k,n,t:n+k}))} <button class=\"btn red\" data-act=\"kokDraw\">${esc(t('kokDraw'))}</button><button class=\"btn\" data-act=\"screen\" data-v=\"standings\">${esc(t('sStand'))}</button></div>`}\n"
    "  else if(isComm()&&r&&r.kind==='grp'&&roundDone(r)&&!S.champ&&r.heats.length>1)banner=")

# ---------- 설정 화면 ----------
rep("    ${triOn()||S.cfg.f3&&f3Race()&&S.mode!=='cut'?`<div class=\"row\" style=\"margin-top:6px\"><button class=\"btn gold\" data-act=\"btOpen\">",
    "    <label class=\"chk\" style=\"margin-top:10px\"><input type=\"checkbox\" id=\"kcd\" data-in=\"cfg.kcd\" ${S.cfg.kcd?'checked':''} ${f3Race()&&!triOn()?'':'disabled'}>${esc(t('kcd'))}</label><p class=\"note\">${esc(t(f3Race()&&!triOn()?'kcdD':'kcdNo'))}</p>\n"
    "    ${kcdOn()?`<label class=\"f\" style=\"width:11rem\">${esc(t('kcdN'))}<input type=\"number\" id=\"kcdN\" min=\"1\" max=\"99\" data-in=\"cfg.kcdN\" value=\"${kcdN()}\"></label>`:''}\n"
    "    <label class=\"chk\" style=\"margin-top:10px\"><input type=\"checkbox\" id=\"one\" data-in=\"cfg.one\" ${S.cfg.one?'checked':''} ${commAnyRes()?'disabled':''}>${esc(t('one'))}</label><p class=\"note\">${esc(t('oneD'))}</p>\n"
    "    ${triOn()||kcdOn()||S.cfg.f3&&f3Race()&&S.mode!=='cut'?`<div class=\"row\" style=\"margin-top:6px\"><button class=\"btn gold\" data-act=\"btOpen\">")
rep("<p class=\"note\">${esc(t('grpKOD'))}</p>`:''}",
    "<p class=\"note\">${esc(t('grpKOD'))}</p>`:''}\n"
    "    ${gKO()?`<label class=\"f\" style=\"width:min(30rem,100%);margin-top:8px\">${esc(t('repN'))}<select id=\"rep\" data-in=\"cfg.rep\" ${commAnyRes()?'disabled':''}>${[0,1,2,3,4,5,6,8].map(n=>`<option value=\"${n}\" ${repN()===n?'selected':''}>${esc(n?t('repNn',{n}):t('repN0'))}</option>`).join('')}</select></label><p class=\"note\">${esc(t('repND'))}</p>`:''}")
rep("if((k==='mode'||k==='cfg.sepT'||k==='cfg.grpN'||k==='cfg.grpKO'||k==='cfg.tri'&&!anyResults())",
    "if((k==='mode'||k==='cfg.sepT'||k==='cfg.grpN'||k==='cfg.grpKO'||(k==='cfg.tri'||k==='cfg.one')&&!anyResults())")

# ---------- CSS ----------
rep("@keyframes f3up{", """.bl .kcdchip{display:inline-flex;align-items:baseline;gap:.4vw;padding:.2vw 1vw;border-radius:99px;background:rgba(0,0,0,.45);border:.2vw solid var(--gold);color:#fff;font-weight:900;font-size:1.6vw}
.bl .kcdchip b{font-family:var(--f-num);font-size:3.2vw;line-height:1;color:var(--gold);font-variant-numeric:tabular-nums}
.bl .kcdchip.low{border-color:var(--red);animation:pulse .5s infinite alternate}.bl .kcdchip.low b{color:#fff}
.kcdrow{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 0;font-weight:800}
.kcdrow b{font-size:1.6em;color:var(--gold)}
@keyframes f3up{""")

open(P, 'w', encoding='utf-8').write(s)
print('ok')
