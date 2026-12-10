"""히어로 2: 엑셀 「조」 칸으로 조를 직접 편성 + 남녀 함께(혼성부) + 지금 명단 엑셀로 내보내기 + 왕중왕전 우승 「히어로즈 킹」 화면(왕관·승리 음악)
    python3 tools/hero2_grpxls_patch.py docs/hero2/index.html
"""
import sys
P=sys.argv[1];s=open(P,encoding='utf-8').read()
if 'commGroupsAuto' in s:print('already');sys.exit(0)
def rep(o,n,c=1):
    global s
    assert s.count(o)==c,(s.count(o),o[:120]);s=s.replace(o,n)
rep("kcd:false,kcdN:10,one:false,rep:0,","kcd:false,kcdN:10,one:false,rep:0,mixI:false,")
rep("kingT:'히어로즈 킹',","kingT:'히어로즈 킹',mixI:'남녀 함께 겨루기 (혼성부)',mixID:'켜면 성별로 나누지 않고 부별(예: 유치부 · 초등부)로만 부문을 만듭니다. 엑셀에 「조」 칸이 있으면 저절로 켜집니다.',rosterOut:'지금 명단 엑셀로 (조 편성용)',grpMan:'엑셀 「조」 칸대로 조를 짰습니다 (1번 대 2번, 3번 대 4번).',grpOver:'{g}조가 {n}명입니다. 한 조는 4명까지라 나누어 넣었습니다.',")
rep("kingT:'Heroes King',","kingT:'Heroes King',mixI:'Boys and girls together (co-ed)',mixID:'Divisions by age group only (e.g. Kinder · Elementary), not by gender. Turns on automatically when the Excel file has a “Group” column.',rosterOut:'Current roster to Excel (for groups)',grpMan:'Groups were taken from the Excel “Group” column (1 v 2, 3 v 4).',grpOver:'Group {g} has {n}; max 4 per group, so it was split.',")
# 조 칸 읽기
rep("parent:String(pick(r,['보호자','부모','학부모'])).trim(),",
    "parent:String(pick(r,['보호자','부모','학부모'])).trim(),grp:(v=>{v=String(v??'').trim();const m=v.match(/\\d+/);return m?String(+m[0]):v})(pick(r,['조','그룹','Group'],['조직'])),")
# 혼성부 + 조 정보 전달
rep("const k=TG&&S.cfg.mixG?divMix(a):divOf(a);if(!G.has(k))G.set(k,[]);G.get(k).push({id:a.id,name:a.name,nameEn:a.nameEn||'',team:a.team||'',coach:a.coach||'',parent:a.parent||''})",
    "const k=TG?(S.cfg.mixG?divMix(a):divOf(a)):(S.cfg.mixI&&!isParentDiv(a.div)?divMix(a):divOf(a));if(!G.has(k))G.set(k,[]);G.get(k).push({id:a.id,name:a.name,nameEn:a.nameEn||'',team:a.team||'',coach:a.coach||'',parent:a.parent||'',grp:a.grp||''})")
# 조 편성: 엑셀 조 칸 우선
rep("function commGroups(players){","""function commGroups(players){const man=players.filter(p=>p.grp),rest=players.filter(p=>!p.grp);if(!man.length)return commGroupsAuto(players);
  const by=new Map();man.forEach(p=>{const k=String(p.grp);if(!by.has(k))by.set(k,[]);by.get(k).push(p.id)});
  const keys=[...by.keys()].sort((a,b)=>((parseInt(a)||1e9)-(parseInt(b)||1e9))||a.localeCompare(b)),out=[];
  keys.forEach(k=>{const ids=by.get(k);if(ids.length>4)S.grpWarn=t('grpOver',{g:k,n:ids.length});const n=Math.ceil(ids.length/4),sz=Math.ceil(ids.length/n);for(let i=0;i<ids.length;i+=sz){const h=newHeat(ids.slice(i,i+sz));h.grp=true;h.gname=k;out.push(h)}});
  if(rest.length)out.push(...commGroupsAuto(rest));return out}
function commGroupsAuto(players){""")
rep("function addRoster(list,replace){","function addRoster(list,replace){if(list.some(a=>a&&a.grp))S.cfg.mixI=true;")
# 양식에 조 칸
rep("  const H=['번호','이름','소속','지도자','부별','성별','생년월일','영문 이름','보호자 (가족 릴레이)'];\n  const ex=[[1,'홍길동 (예시)','경민태권도','김관장','6세부','남','2021-03-05','Gildong Hong','홍길동 아빠'],[2,'김하나 (예시)','경민태권도','김관장','7세부','여','','Hana Kim','김하나 엄마'],[3,'홍아빠 (예시)','경민태권도','김관장','아빠부','남','','','']];",
    "  const H=['번호','이름','소속','지도자','부별','조','성별','생년월일','영문 이름','보호자 (가족 릴레이)'];\n  const ex=[[1,'홍길동 (예시)','경민태권도','김관장','유치부',1,'남','2021-03-05','Gildong Hong','홍길동 아빠'],[2,'김하나 (예시)','경민태권도','김관장','유치부',1,'여','','Hana Kim','김하나 엄마'],[3,'이초등 (예시)','경민태권도','김관장','초등부',1,'남','','',''],[4,'홍아빠 (예시)','경민태권도','김관장','아빠부','','남','','','']];")
rep("['부별 + 성별로 경기 부문이 나뉩니다 (예: 6세 남자부, 6세 여자부).']]);",
    "['부별 + 성별로 경기 부문이 나뉩니다 (예: 6세 남자부, 6세 여자부).'],[''],['조 (생활체육 조 경기용, 비워도 됩니다): 같은 부별 안에서 한 조에 4명까지 같은 숫자를 적습니다.'],['  적은 순서대로 1번 · 2번 · 3번 · 4번이고, 조 안 토너먼트는 1번 대 2번, 3번 대 4번입니다.'],['  조 칸이 있으면 「남녀 함께 겨루기」가 켜져 부별(예: 유치부 · 초등부)로만 부문이 나뉩니다.'],['  조를 비운 선수는 앱이 남은 선수끼리 조를 짭니다.']]);")
# 지금 명단 내보내기
rep("function downloadTemplate(){","""function rosterOut(){if(!window.XLSX)return toast(t('xlsLib'));
  const H=['번호','이름','소속','지도자','부별','조','성별','생년월일','영문 이름','보호자 (가족 릴레이)'];
  const rows=(S.roster||[]).map((a,i)=>[i+1,a.name,a.team||'',a.coach||'',a.div||'',a.grp||'',a.gender||'','',a.nameEn||'',a.parent||'']);
  const ws=XLSX.utils.aoa_to_sheet([H,...rows]);ws['!cols']=[{wch:6},{wch:14},{wch:16},{wch:10},{wch:12},{wch:6},{wch:6},{wch:12}];
  const wb=XLSX.utils.book_new();XLSX.utils.book_append_sheet(wb,ws,'선수명단');
  const blob=new Blob([XLSX.write(wb,{bookType:'xlsx',type:'array'})],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='태권히어로_명단_조편성.xlsx';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}
function downloadTemplate(){""")
rep("    case'tpl':downloadTemplate();break;","    case'tpl':downloadTemplate();break;\n    case'rosterOut':rosterOut();break;")
rep("     ${canDownload()?`<button class=\"btn ghost\" data-act=\"tpl\">⬇ ${esc(t('tplDl'))}</button>`:''}\n    </div>",
    "     ${canDownload()?`<button class=\"btn ghost\" data-act=\"tpl\">⬇ ${esc(t('tplDl'))}</button>`:''}\n     ${canDownload()&&(S.roster||[]).length?`<button class=\"btn ghost\" data-act=\"rosterOut\">⬇ ${esc(t('rosterOut'))}</button>`:''}\n    </div>")
# 설정: 혼성부
rep("    ${isComm()?`<label class=\"chk\" style=\"margin-top:8px\"><input type=\"checkbox\" id=\"sepT\"",
    "    ${isTeamGame()?'':`<label class=\"chk\" style=\"margin-top:8px\"><input type=\"checkbox\" id=\"mixI\" data-in=\"cfg.mixI\" ${S.cfg.mixI?'checked':''}>${esc(t('mixI'))}</label><p class=\"note\">${esc(t('mixID'))}</p>`}\n    ${isComm()?`<label class=\"chk\" style=\"margin-top:8px\"><input type=\"checkbox\" id=\"sepT\"")
rep("if((k==='mode'||k==='cfg.sepT'||","if((k==='mode'||k==='cfg.mixI'||k==='cfg.sepT'||")
open(P,'w',encoding='utf-8').write(s);print('ok')
