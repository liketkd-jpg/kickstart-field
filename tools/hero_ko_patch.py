# 히어로 1·2: 생활체육 「전체 토너먼트」(조 안 1:1) + 일반 방식 「전체 토너먼트」(부문 전체 1:1)
import sys
f=sys.argv[1];s=open(f).read()
assert 'GKO:START' not in s,'already'
def rep(o,n,cnt=1):
    global s
    c=s.count(o); assert c>=1,('missing',f,o[:90]); s=s.replace(o,n,cnt)
# --- 핵심 함수 ---
rep("const isComm=()=>S.mode==='community';",
"""const isComm=()=>S.mode==='community';
/* GKO:START — 전체 토너먼트
   생활체육(cfg.grpKO): 조 안에서 1번 대 2번 · 3번 대 4번이 네 레인에서 동시에 뛰고(첫 판 'gsemi'), 이긴 두 명이 조 결승('grp').
     조 결승 이긴 아이 금 · 진 아이 은 · 첫 판에서 진 아이 동. 3명 조는 3번이 부전승으로 결승에 오름. 조 1등은 그대로 왕중왕전.
   일반 방식(mode 'ko'): 부문 전체를 추첨해 두 명씩 1:1 토너먼트(왕중왕전과 같은 대진표 · 부전승 · 두 판 동시). 우승 금 · 준우승 은 · 4강 동. */
const isKO=()=>S.mode==='ko',isBr=()=>isComm()||isKO(),gKO=()=>isComm()&&!!S.cfg.grpKO;
function kokSlots(W){let B=2;while(B<W.length)B*=2;const pairs=B/2,byes=B-W.length;
  const byeAt=new Set(shuffle([...Array(pairs).keys()]).slice(0,byes)),pl=shuffle(W),slots=[];let k=0;
  for(let p=0;p<pairs;p++){if(byeAt.has(p)){const top=Math.random()<.5;slots.push(top?pl[k++]:null,top?null:pl[k++])}else slots.push(pl[k++],pl[k++])}
  return slots}
function gkoSemi(groups){const heats=[];
  groups.forEach((g,gi)=>{if(g.length<3)return;const h=newHeat(g.length===4?g:[g[0],g[1],null,null]);h.pair=true;h.gs=true;h.g=gi;if(g.length===3)h.bye=g[2];heats.push(h)});
  return{kind:'gsemi',groups,heats}}
function gkoFinalists(r,gi){const g=r.groups[gi];if(g.length<3)return g.slice();const h=r.heats.find(x=>x.g===gi);if(!h)return g.slice();
  const w=[0,2].filter(i=>h.lanes[i]!=null).map(i=>h.lanes[i+1]==null||pairWin(h,i)?h.lanes[i]:h.lanes[i+1]);if(h.bye!=null)w.push(h.bye);return w}
function gkoLosers(r,gi){const h=r&&r.heats.find(x=>x.g===gi);if(!h)return[];return[0,2].filter(i=>h.lanes[i]!=null&&h.lanes[i+1]!=null).map(i=>pairWin(h,i)?h.lanes[i+1]:h.lanes[i])}
function gkoFinals(){const r=curRound();if(!r||r.kind!=='gsemi'||!roundDone(r)||S.rounds.some(x=>x.kind==='grp'))return;
  const heats=r.groups.map((g,gi)=>{const h=newHeat(gkoFinalists(r,gi));h.grp=true;h.g=gi;return h});
  S.rounds.push({kind:'grp',ko:true,heats});S.cur={r:S.rounds.length-1,h:0};S.board='live';R={phase:'idle',count:0,start:0,go:0};commit();sfx('whoosh')}
const koLabel=s=>s<=2?t('final'):s===4?t('semi'):t('koR',{n:s});
/* GKO:END */""")
# 왕중왕전 추첨: 전체 토너먼트(일반)에서는 부문 전체로 다시 추첨
rep("""  const g=S.rounds.find(r=>r.kind==='grp');if(!g||!roundDone(g)||kokStarted())return;
  const W=grpWinners(g);if(W.length<2)return;
  let B=2;while(B<W.length)B*=2;const pairs=B/2,byes=B-W.length;
  const byeAt=new Set(shuffle([...Array(pairs).keys()]).slice(0,byes)),pl=shuffle(W),slots=[];let k=0;
  for(let p=0;p<pairs;p++){if(byeAt.has(p)){const top=Math.random()<.5;slots.push(top?pl[k++]:null,top?null:pl[k++])}else slots.push(pl[k++],pl[k++])}""",
"""  let W;if(isKO()){if(kokStarted())return;W=(S.players||[]).map(p=>p.id)}
  else{const g=S.rounds.find(r=>r.kind==='grp');if(!g||!roundDone(g)||kokStarted())return;W=grpWinners(g)}
  if(W.length<2)return;const slots=kokSlots(W);""")
rep("const kokLabel=s=>s<=2?t('kokFin'):s===4?t('kokSemi'):t('kokR',{n:s});","const kokLabel=s=>isKO()?koLabel(s):s<=2?t('kokFin'):s===4?t('kokSemi'):t('kokR',{n:s});")
# 대진표 전광판
rep("""  const title=`<div class="kokhead"><span class="kokt">${esc(t('kokEn'))}</span>${S.lang==='en'?'':`<small>${esc(t('kok'))}</small>`}</div>`;
  if(!g)return`<div class="empty">${esc(t('noDraw'))}</div>`;""",
"""  const title=`<div class="kokhead"><span class="kokt">${esc(t(isKO()?'koEn':'kokEn'))}</span>${S.lang==='en'?'':`<small>${esc(t(isKO()?'mKO':'kok'))}</small>`}</div>`;
  if(!g&&!K.length)return`<div class="empty">${esc(t('noDraw'))}</div>`;""")
rep("  if(!K.length){const W=g.heats.map(","  if(!K.length&&g&&g.kind==='grp'){const W=g.heats.map(")
# 대진 만들기
rep("""  if(ids.length&&isComm()){rounds.push({kind:'grp',heats:commGroups(players)});return {players,rounds,cur:{r:0,h:0},champ:null,lastHeat:null}}""",
"""  if(ids.length&&isComm()){const gh=commGroups(players),groups=gh.map(h=>h.lanes.filter(x=>x!=null));
    if(gKO()&&groups.some(g=>g.length>=3))rounds.push(gkoSemi(groups));else rounds.push({kind:'grp',heats:gh});
    return {players,rounds,cur:{r:0,h:0},champ:null,lastHeat:null}}
  if(ids.length&&isKO()){if(ids.length<2)rounds.push({kind:'tour',final:true,heats:[newHeat(ids)]});else rounds.push(kokRoundOf(kokSlots(ids),Date.now()));
    return {players,rounds,cur:{r:0,h:0},champ:null,lastHeat:null}}""")
# 이름
rep("""  if(r.kind==='grp')return t('grpRound');if(r.kind==='kok')return kokLabel(r.size);""",
"""  if(r.kind==='gsemi')return t('gkoSemi');if(r.kind==='grp')return t(r.ko?'gkoFin':'grpRound');if(r.kind==='kok')return kokLabel(r.size);""")
rep("""function heatLabel(hi,n,ri){const rr=S.rounds&&S.rounds[ri??S.cur.r],hh=rr&&rr.kind==='kok'&&rr.heats[hi];""",
"""function heatLabel(hi,n,ri){const rr0=S.rounds&&S.rounds[ri??S.cur.r];if(rr0&&rr0.kind==='gsemi'&&rr0.heats[hi])return _heatLabel(rr0.heats[hi].g,n);
  const rr=rr0,hh=rr&&rr.kind==='kok'&&rr.heats[hi];""")
# 남은 라운드 예상
rep("""  if(last.kind==='grp'){const n=last.heats.length;""","""  if(last.kind==='gsemi'){const n=last.groups.length;out.push({n,heats:n,final:n<2,gfin:true});if(n<2)return out;let B=2;while(B<n)B*=2;for(let z=B;z>=2;z/=2)out.push({n:z,heats:Math.ceil(z/4),final:z===2,kok:true});return out}
  if(last.kind==='grp'){const n=last.heats.length;""")
# 다음 라운드
rep("""  if(r.kind==='grp'){kokDraw();return}""","""  if(r.kind==='gsemi'){gkoFinals();return}
  if(r.kind==='grp'){kokDraw();return}""")
rep("const canNext=(r.kind==='cut'&&S.mode==='both')||(r.kind==='tour'&&!r.final)||(r.kind==='kok'&&!r.final);",
    "const canNext=(r.kind==='cut'&&S.mode==='both')||(r.kind==='tour'&&!r.final)||(r.kind==='kok'&&!r.final)||r.kind==='gsemi';")
rep("else if(isComm()&&r&&r.kind==='kok'&&r.drawn&&!kokStarted()&&!roundDone(r))banner=","else if(isBr()&&r&&r.kind==='kok'&&r.drawn&&!kokStarted()&&!roundDone(r))banner=")
rep("else if(S.board==='bracket')body=isComm()?boardKok():boardBracket();","else if(S.board==='bracket')body=isBr()?boardKok():boardBracket();")
# 결과 보내기: 동메달(첫 판 진 아이 · 4강 진 아이)
rep("""      g.heats.forEach((h,hi)=>{if(!h.done)return;const o=heatOrder(h);[0,1,2,3].filter(i=>h.lanes[i]!=null).forEach(i=>{const ix=o.indexOf(i);add(h.lanes[i],g.heats.length>1?`${k} ${hi+1}조`:k,ix<0?3:Math.min(ix+1,3))})});""",
"""      g.heats.forEach((h,hi)=>{if(!h.done)return;const o=heatOrder(h);const dv=g.heats.length>1?`${k} ${hi+1}조`:k;[0,1,2,3].filter(i=>h.lanes[i]!=null).forEach(i=>{const ix=o.indexOf(i);add(h.lanes[i],dv,ix<0?3:Math.min(ix+1,3))});
        if(g.ko)gkoLosers((d.rounds||[]).find(r=>r.kind==='gsemi'),h.g??hi).forEach(pid=>add(pid,dv,3))});""")
rep("""    if(!d.champ)return;
    d.champ.order.slice(0,4)""","""    const K=(d.rounds||[]).filter(r=>r.kind==='kok');
    if(K.length){const kf=K.find(r=>r.final&&r.matches[0].w!=null);if(!kf)return;const add=(pid,rank)=>{const p=d.players.find(x=>x.id===pid)||{};rows.push({kind:'medal',div:k,rank,name:p.name||'',team:p.team||'',coach:p.coach||''})};
      const m=kf.matches[0];add(m.w,1);add(m.w===m.a?m.b:m.a,2);const sf=K.find(r=>r.size===4);if(sf)sf.matches.forEach(x=>{if(x.w!=null&&x.a!=null&&x.b!=null)add(x.w===x.a?x.b:x.a,3)});return}
    if(!d.champ)return;
    d.champ.order.slice(0,4)""")
# 설정 화면
rep("""${[['community','mComm'],['cut','mCut'],['tour','mTour'],['both','mBoth']].map(""","""${[['community','mComm'],['ko','mKO'],['cut','mCut'],['tour','mTour'],['both','mBoth']].map(""")
rep("""<select id="perHeat" data-in="perHeat" ${isComm()?'disabled':''}>""","""<select id="perHeat" data-in="perHeat" ${isBr()?'disabled':''}>""")
rep("""    ${isComm()?`<label class="chk" style="margin-top:8px"><input type="checkbox" id="sepT\"""",
"""    ${isComm()?`<label class="f" style="width:min(30rem,100%);margin-top:8px">${esc(t('grpKO'))}<select id="grpKO" data-in="cfg.grpKO" ${commAnyRes()?'disabled':''}><option value="0" ${S.cfg.grpKO?'':'selected'}>${esc(t('grpKO0'))}</option><option value="1" ${S.cfg.grpKO?'selected':''}>${esc(t('grpKO1'))}</option></select></label><p class="note">${esc(t('grpKOD'))}</p>`:''}
    ${isComm()?`<label class="chk" style="margin-top:8px"><input type="checkbox" id="sepT\"""")
rep("  if(k==='cfg.grpN')val=parseInt(val)||4;","  if(k==='cfg.grpN')val=parseInt(val)||4;\n  if(k==='cfg.grpKO')val=val==='1'||val===true;")
rep("if((k==='mode'||k==='cfg.sepT'||k==='cfg.grpN')&&","if((k==='mode'||k==='cfg.sepT'||k==='cfg.grpN'||k==='cfg.grpKO')&&")
# 글자
ko="mKO:'전체 토너먼트 (두 명씩 1:1)',mKOD:'부문 전체를 추첨으로 두 명씩 짝지어 겨루고, 이긴 아이만 다음 판으로 올라갑니다. 네 레인에서 두 판을 함께 뛰고, 인원이 맞지 않으면 부전승도 함께 추첨합니다. 우승 금 · 준우승 은 · 4강 동.',koEn:'KNOCKOUT',koR:'{n}강',gkoSemi:'조 첫 판',gkoFin:'조 결승',grpKO:'조 안 진행 방식',grpKO0:'한 번에 뛰기 (기록 순서로 메달)',grpKO1:'전체 토너먼트 (1번 대 2번 · 3번 대 4번 → 결승)',grpKOD:'전체 토너먼트: 조 안에서 1번 대 2번, 3번 대 4번이 네 레인에서 동시에 뛰고, 이긴 두 명이 조 결승을 합니다. 결승 이긴 아이 금 · 진 아이 은 · 첫 판에서 진 아이 동. 3명 조는 3번이 부전승으로 결승에 오릅니다. 조 1등은 그대로 왕중왕전에 나갑니다.',"
en="mKO:'Knockout (1 vs 1)',mKOD:'Everyone in the division is drawn into 1-vs-1 matches and only winners move on. Two matches run at once on four lanes; byes are drawn too when numbers are uneven. Winner gold, runner-up silver, semi-finalists bronze.',koEn:'KNOCKOUT',koR:'Round of {n}',gkoSemi:'Group round 1',gkoFin:'Group final',grpKO:'Inside each group',grpKO0:'Run together (medals by time)',grpKO1:'Knockout (1 v 2 · 3 v 4 → final)',grpKOD:'Knockout: in each group 1 v 2 and 3 v 4 race at once on four lanes, then the two winners race the group final. Final winner gold, runner-up silver, round-1 losers bronze. In a group of 3, runner 3 gets a bye to the final. Group winners still go on to the Champion of Champions.',"
rep("mode:'경기 방식',","mode:'경기 방식',"+ko)
rep("mode:'Format',","mode:'Format',"+en)
open(f,'w').write(s);print('ok',f)
