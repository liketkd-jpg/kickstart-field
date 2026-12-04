"""히어로 1·2 앱 안 「사용 방법」(사용 설명서) 고치기.

- 히어로 1: 디자인 형식 · 생활체육 조 경기/왕중왕전 · 전체 토너먼트 단원을 더하고, 경기 방식 설명을 새 방식에 맞춥니다.
- 히어로 2: 사용 방법 창(그림 없이 글로만)을 새로 넣습니다. 경기 종류 · 킥 배틀/제미타 센서 · 결승 3라운드 · 레벨업 단원 포함.

한 번만 실행하면 됩니다 (이미 들어가 있으면 건너뜀). 다음부터 기능을 바꿀 때는 이 스크립트가 아니라
앱 안의 HMAN 배열을 직접 고치세요 (CLAUDE.md 규칙).
    python3 tools/hero_manual_patch.py docs/hero/index.html docs/hero2/index.html
"""
import json, re, subprocess, sys

H1, H2 = sys.argv[1], sys.argv[2]

DESIGN = {'id': 'design', 'img': [],
  'ko': {'t': '디자인 형식 · 전광판 효과', 'lead': '화면 맨 위 🎨 단추로 대회 분위기를 고릅니다. 고른 형식은 저장되어 다음에 켜도 그대로입니다.',
         's': ['1타입 히어로: 밝고 힘찬 히어로 화면입니다. 어린이 대회에 잘 맞습니다.',
               '2타입 럭셔리: 검정 바탕에 금색 글씨의 차분하고 고급스러운 화면입니다. 큰 대회 · 왕중왕전 · 시상 화면에 잘 어울립니다.',
               '형식을 바꾸면 운영 화면 · 전광판 새 창 · QR로 연 전광판이 함께 바뀝니다. 경기 중에 바꿔도 기록은 그대로입니다.',
               '전광판 빛 · 흔들림 효과: 1·2타입 모두 저절로 나옵니다. 출발할 때 번쩍, 달릴 때 빛줄기, 도착할 때 화면 흔들림과 충격파, 1등 레인에 빛이 납니다.',
               '입장 소개 · 신기록 알림 · 관중 응원 미터 · 결승선 카메라는 「설정」의 「대회 연출 (켜기·끄기)」에서 따로 켜고 끕니다.'],
         'tip': '대회 전에 전광판 새 창을 TV에 띄워 두고 두 형식을 바꿔 보며 행사장 조명에 맞는 쪽을 고르세요.'},
  'en': {'t': 'Design type · board effects', 'lead': 'Pick the look with the 🎨 switch at the top. Your choice is saved.',
         's': ['Type 1 Hero: the bright, bold hero look. Great for kids’ events.',
               'Type 2 Luxury: black and gold, calm and premium. Suits big events, the Champion of Champions and awards.',
               'Switching changes the operator screen, the scoreboard window and QR scoreboards together. Results are kept.',
               'Light & shake effects play automatically in both types: a flash at the start, light trails while running, a shake and shock wave at the finish, a glow on the winning lane.',
               'Runner intros, record alert, cheer meter and finish camera are switched in Setup → “Show effects”.'],
         'tip': 'Before the event, open the scoreboard on the TV and try both looks under the venue lighting.'}}

COMM = {'id': 'comm', 'img': [],
  'ko': {'t': '생활체육 조 경기 · 왕중왕전', 'lead': '「설정」 → 경기 방식에서 「생활체육 조 경기 + 왕중왕전」을 고르면, 모든 아이가 조 경기로 메달을 받고 조 1등끼리 왕중왕전으로 트로피를 겨룹니다.',
         'h1': '① 조 경기 (메달)',
         's': ['한 조 인원: 2명 · 3명 · 4명 중에서 고릅니다. 딱 나누어떨어지지 않으면 조마다 인원이 고르게 나뉩니다 (한 조는 최대 4명).',
               '같은 소속 떨어뜨리기: 켜 두면 같은 도장 아이들이 한 조에 몰리지 않게 나눕니다.',
               '조 안 진행 방식 「한 번에 뛰기」: 조원이 함께 한 번 뛰고 기록 순서로 1등 금 · 2등 은 · 나머지는 모두 동메달입니다.',
               '조 안 진행 방식 「전체 토너먼트」: 1번 대 2번, 3번 대 4번이 네 레인에서 동시에 뛰고, 이긴 두 명이 조 결승을 합니다. 결승 이긴 아이 금 · 진 아이 은 · 첫 판에서 진 아이 동. 3명 조는 3번이 부전승으로 결승에 오릅니다.',
               '「부문 편성하고 대진 만들기」를 누르면 조가 짜이고, 「경기 진행」에서 조를 차례로 뜁니다.'],
         'h2': '② 왕중왕전 (조 1등 → 결승 → 트로피)',
         's2': ['조 경기가 모두 끝나면 노란 띠에 「조 경기가 모두 끝났습니다. 조 1등 ○명이 왕중왕전에 나갑니다」가 나옵니다.',
                '「🎲 왕중왕전 대진 추첨」을 누르면 같은 부문의 조 1등들이 1:1 대진표로 추첨됩니다. 인원이 맞지 않으면 부전승도 함께 추첨됩니다.',
                '추첨이 마음에 들지 않으면 「🎲 다시 추첨」을 누릅니다. 첫 경기를 시작하기 전까지만 됩니다.',
                '왕중왕전은 네 레인에서 두 판을 함께 뜁니다. 이긴 아이만 「다음 라운드 →」로 올라가 준결승을 거쳐 왕중왕전 결승까지 갑니다.',
                '전광판 「대진표」 화면에 왕중왕전 대진이 보이고, 결승에서 이긴 아이가 「왕중왕전 우승」으로 트로피를 받습니다.',
                '조가 하나뿐인 부문은 왕중왕전 없이 조 1등이 바로 우승입니다.'],
         'tip': '메달(금·은·동)은 조 경기 결과로, 트로피는 왕중왕전 우승자 한 명에게 갑니다. 왕중왕전 전에 「결과 복사」로 조 메달 결과를 챙겨 두면 시상이 편합니다.'},
  'en': {'t': 'Group races · Champion of Champions', 'lead': 'Choose “Group races + Champion of Champions” as the format. Every child gets a medal from the group race, then the group winners race for the trophy.',
         'h1': '① Group races (medals)',
         's': ['Kids per group: 2, 3 or 4. Uneven numbers are spread as evenly as possible (max 4).',
               'Separate same team: kids from one dojang are spread over different groups.',
               'Inside each group “Run together”: the group runs once; 1st gold, 2nd silver, everyone else bronze.',
               'Inside each group “Knockout”: 1 v 2 and 3 v 4 race at once on four lanes, then the two winners race the group final. Winner gold, runner-up silver, round-1 losers bronze. In a group of 3, runner 3 gets a bye.',
               'Press “Build divisions & heats”, then run the groups in Run Event.'],
         'h2': '② Champion of Champions (group winners → final → trophy)',
         's2': ['When all groups are done, the yellow bar says how many group winners go on.',
                '“🎲 Draw the Champions bracket” draws the group winners of the division into 1-vs-1 matches, with byes when needed.',
                '“🎲 Draw again” works until the first match starts.',
                'Two matches run at once on four lanes. Winners move on with “Next round →” through the semifinal to the Champions Final.',
                'The Bracket screen shows the draw; the final winner is the Champion of Champions and gets the trophy.',
                'A division with only one group has no Champions round: the group winner is champion.'],
         'tip': 'Medals come from the group races; the trophy goes to the one Champion. Copy the group results before the Champions round to make the awards easy.'}}

KO = {'id': 'ko', 'img': [],
  'ko': {'t': '전체 토너먼트 (두 명씩 1:1)', 'lead': '경기 방식에서 「전체 토너먼트 (두 명씩 1:1)」를 고르면 부문 전체를 추첨으로 두 명씩 짝지어, 이긴 아이만 다음 판으로 올라갑니다.',
         's': ['「부문 편성하고 대진 만들기」를 누르면 부문 전체가 1:1 대진표로 추첨됩니다. 인원이 맞지 않으면 부전승도 함께 추첨됩니다.',
               '네 레인에서 두 판을 함께 뜁니다. 한 판에서 기록(페널티 포함)이 빠른 아이가 이깁니다.',
               '한 라운드가 끝나면 노란 띠의 버튼을 눌러 이긴 아이들로 다음 판을 만듭니다.',
               '우승 금 · 준우승 은 · 4강에서 진 두 명 동메달입니다.',
               '전광판 「대진표」 화면에서 라운드마다 누가 올라갔는지 보입니다.'],
         'tip': '생활체육 모드의 「조 안 진행 방식 → 전체 토너먼트」는 조 안에서만 1:1로 겨루는 것이고, 이 방식은 부문 전체가 하나의 대진표입니다.'},
  'en': {'t': 'Knockout (1 vs 1)', 'lead': 'With “Knockout (1 vs 1)” the whole division is drawn into pairs and only winners move on.',
         's': ['“Build divisions & heats” draws the whole division into 1-vs-1 matches, with byes when needed.',
               'Two matches run at once on four lanes. The faster time (with penalties) wins.',
               'When a round ends, press the button in the yellow bar to build the next round from the winners.',
               'Winner gold, runner-up silver, both semifinal losers bronze.',
               'The Bracket screen shows who moved on each round.'],
         'tip': 'In group mode, “Inside each group → Knockout” is 1-vs-1 only inside a group; this format is one bracket for the whole division.'}}

SETUP_KO_OLD = "경기 방식: 「컷오프만」(모두 한 번씩 뛰고 기록순), 「토너먼트만」(4명씩 조, 조별 상위가 다음 라운드), 「컷오프 후 토너먼트」 중에서 고릅니다."
SETUP_KO_NEW = "경기 방식: 「컷오프만」(모두 한 번씩 뛰고 기록순), 「토너먼트만」(4명씩 조, 조별 상위가 다음 라운드), 「컷오프 후 토너먼트」, 「생활체육 조 경기 + 왕중왕전」, 「전체 토너먼트 (두 명씩 1:1)」 중에서 고릅니다. 뒤의 두 방식은 따로 단원이 있습니다."
SETUP_EN_OLD = "Format: Cut-off only (everyone runs once, ranked by time), Tournament only (heats of 4, top runners advance), or Cut-off then tournament."
SETUP_EN_NEW = "Format: Cut-off only (everyone runs once, ranked by time), Tournament only (heats of 4, top runners advance), Cut-off then tournament, Group races + Champion of Champions, or Knockout (1 vs 1). The last two have their own chapters."

# 렌더러: 그림이 없어도 s2 를 보이고, 목록 제목(h1·h2)을 붙입니다.
OLD_BODY = "else body=sec.img.map(fig).join('')+ol(c.s);"
NEW_BODY = "else body=sec.img.map(fig).join('')+hd(c.h1)+ol(c.s)+(sec.img.length<2&&c.s2?hd(c.h2)+ol(c.s2):'');"
OLD_OL = "const ol=a=>a&&a.length?"
NEW_OL = "const hd=x=>x?`<p class=\"manh\"><b>${esc(x)}</b></p>`:'';const ol=a=>a&&a.length?"
MANH_CSS = ".manh{margin:4px 0 8px;color:var(--gold)}\n"


def js(o):
    return json.dumps(o, ensure_ascii=False)


def hman_span(s):
    a = s.index('const HMAN=[')
    b = s.index('\nlet MAN=null;', a)
    return a, b


def eval_hman(s):
    a, b = hman_span(s)
    code = s[a:b].replace('const HMAN=', 'globalThis.HMAN=', 1) + '\nprocess.stdout.write(JSON.stringify(HMAN))'
    return json.loads(subprocess.run(['node', '-e', code], capture_output=True, text=True, check=True).stdout)


def fix_renderer(s):
    if NEW_BODY not in s:
        assert s.count(OLD_BODY) == 1 and s.count(OLD_OL) == 1
        s = s.replace(OLD_BODY, NEW_BODY).replace(OLD_OL, NEW_OL)
    if '.manh{' not in s:
        s = s.replace('.manlead{', MANH_CSS + '.manlead{', 1)
    return s


# ---------------- 히어로 1 ----------------
s = open(H1, encoding='utf-8').read()
if "id:'comm'" not in s and '"id":"comm"' not in s:
    i = s.index(" {id:'faq',img:[],")
    s = s[:i] + ''.join(' ' + js(x) + ',\n\n' for x in (DESIGN, COMM, KO)) + s[i:]
    assert SETUP_KO_OLD in s and SETUP_EN_OLD in s
    s = s.replace(SETUP_KO_OLD, SETUP_KO_NEW).replace(SETUP_EN_OLD, SETUP_EN_NEW)
s = fix_renderer(s)
open(H1, 'w', encoding='utf-8').write(s)
H1MAN = {x['id']: x for x in eval_hman(s)}
print('hero1 manual:', [x for x in H1MAN])

# ---------------- 히어로 2 ----------------
s2 = open(H2, encoding='utf-8').read()
if 'const HMAN=' in s2:
    print('hero2 already has a manual — skipped')
    sys.exit(0)

h1 = open(H1, encoding='utf-8').read()


def grab(src, start, end):
    a = src.index(start)
    b = src.index(end, a)
    return src[a:b]


def textonly(sec, ko=None, en=None):
    o = json.loads(json.dumps(sec))
    o['img'] = []
    if ko: o['ko'].update(ko)
    if en: o['en'].update(en)
    return o


START = textonly(H1MAN['start'],
    {'lead': '화면 맨 위 줄에서 모든 기능으로 갑니다.',
     's': H1MAN['start']['ko']['s'] + ['📖 사용 방법: 지금 보고 계신 이 설명서입니다. 🎨 단추로 디자인 형식(1타입 히어로 · 2타입 럭셔리)을 바꿉니다.']},
    {'lead': 'Everything starts from the top bar.',
     's': H1MAN['start']['en']['s'] + ['📖 How to use opens this guide. 🎨 switches the design type (Hero · Luxury).']})

GAMES = {'id': 'games', 'img': [],
  'ko': {'t': '경기 종류', 'lead': '「설정」의 「경기 종류」에서 오늘 할 경기를 고릅니다. 부문마다 따로 정할 수 있습니다.',
         's': ['개인 히어로 런: 한 명씩 코스를 달려 기록을 겨룹니다 (히어로 1과 같은 방식). 결승 3라운드 · 생활체육 · 전체 토너먼트도 이 경기에서 씁니다.',
               '팀 릴레이: 같은 도장 아이들이 한 팀이 되어 이어 달립니다. 주자가 다음 주자를 터치할 때 레인 버튼(또는 심판 폰)을 누르고, 마지막 주자가 도착하면 한 번 더 누릅니다. 「팀 인원」을 2~6명 중에서 고릅니다.',
               '가족 릴레이: 아이가 먼저 코스를 뛰고 터치하면 엄마나 아빠가 이어 뜁니다. 아빠부 · 엄마부는 「개인 히어로 런」에서 부별로 따로 겨룹니다.',
               '히어로 킥 배틀: 정해진 시간 동안 발차기 횟수로 악당의 체력을 깎습니다. 개인전과 팀전(도장 팀)이 있습니다. 자세한 것은 「킥 배틀 · 제미타 센서」 단원을 보세요.'],
         'tip': '경기 종류를 바꾸면 「부문 편성하고 대진 만들기」를 다시 눌러 주세요.'},
  'en': {'t': 'Game types', 'lead': 'Pick today’s game under Setup → “Game type”.',
         's': ['Hero Run: one child per lane runs the course for time (same as Heroes 1). The 3-round final, group mode and knockout use this game.',
               'Team relay: kids from one dojang run as a team. Press the lane button (or judge phone) at each hand-off and once more when the last runner finishes. Pick 2–6 per team.',
               'Family relay: the child runs first, then mum or dad. Dad and Mum divisions race separately in Hero Run.',
               'Hero Kick Battle: kicks in a set time drain the villain’s health. Solo or team (dojang). See “Kick Battle · Zemita sensors”.'],
         'tip': 'After changing the game type, press “Build divisions & heats” again.'}}

KICK = {'id': 'kick', 'img': [],
  'ko': {'t': '킥 배틀 · 제미타 센서', 'lead': '「히어로 킥 배틀」에서는 발차기 횟수만큼 악당 체력이 깎이고, 많이 찬 순서로 순위가 정해집니다.',
         'h1': '① 킥 배틀 진행',
         's': ['킥 배틀 종류: 「개인전」 또는 「팀전 (도장 팀)」을 고릅니다.',
               '킥 배틀 시간(초): 한 판에 발차기를 하는 시간입니다.',
               '발차기 1회 = 레인 무선 버튼 1번, 심판 폰의 「발차기 +1」 1번, 또는 제미타 센서 1번입니다.',
               '네 레인이 함께 악당 체력을 깎습니다. 운석 부하들 → 다크 메테오 → 메가 메테오, 체력이 0이 되면 더 강한 보스가 나옵니다 (3단계 보스).',
               '시간이 끝나면 저절로 마감되고, 많이 찬 순서로 순위가 나옵니다.'],
         'h2': '② 제미타 발차기 센서 (블루투스)',
         's2': ['「설정」 → 경기 종류 → 「🦶 제미타 발차기 센서」를 누릅니다 (경기 진행 화면에도 단추가 있습니다).',
                '레인마다 「연결」을 누르고 목록에서 ZEMITA 센서를 고릅니다. 「연결됨」이 뜨면 됩니다.',
                '경기 전에 센서를 차 보면 「연습」 숫자만 올라갑니다. 「연습 숫자 0으로」로 지울 수 있습니다.',
                '신호 읽는 방법은 보통 「신호 1번 = 발차기 1회」로 둡니다. 한 번 찼는데 두 번 세지면 「겹침 무시(ms)」를 늘리세요.',
                '「연결 끊김」이 뜨면 그 레인의 「연결」을 다시 누릅니다.'],
         'tip': '센서는 크롬(노트북 · 안드로이드)에서만 됩니다. 인터넷 주소 또는 이 노트북(localhost)으로 연 화면에서 연결하세요. 아이폰 사파리는 블루투스를 지원하지 않습니다.'},
  'en': {'t': 'Kick Battle · Zemita sensors', 'lead': 'In Hero Kick Battle each kick drains the villain’s health; the most kicks rank first.',
         'h1': '① Running a battle',
         's': ['Battle type: Solo or Team (dojang).',
               'Battle time (s): length of one battle.',
               'One kick = one lane button press, one “Kick +1” on a judge phone, or one Zemita sensor hit.',
               'All four lanes drain the villain together; at zero a stronger boss appears (3 bosses).',
               'The battle ends by itself when time is up and ranks by kicks.'],
         'h2': '② Zemita kick sensors (Bluetooth)',
         's2': ['Setup → Game type → “🦶 Zemita kick sensors” (also on the Run screen).',
                'Press “Connect” for each lane and choose the ZEMITA sensor. Wait for “Connected”.',
                'Before the battle, kicks only raise the practice count. “Reset practice” clears it.',
                'Keep “1 signal = 1 kick”. If one kick counts twice, raise “Ignore repeats within (ms)”.',
                'If a lane shows “Disconnected”, press Connect again.'],
         'tip': 'Sensors work only in Chrome (laptop or Android), opened from the web address or this laptop (localhost). iPhone Safari has no Bluetooth.'}}

F3 = {'id': 'f3', 'img': [],
  'ko': {'t': '결승 3라운드', 'lead': '「개인 히어로 런」에서 결승이 있는 방식(토너먼트만 · 컷오프 후 토너먼트 · 생활체육 왕중왕전)일 때 「🏆 결승 3라운드」를 켜면 결승을 세 라운드로 치릅니다.',
         's': ['1라운드 장애물 달리기: 통과 · 점프 · 돌아오기. 1등 100점, 1등보다 1초 늦을 때마다 10점 감점입니다 (0점 아래로는 안 내려갑니다).',
               '2라운드 스피드 발차기: 정한 시간(「2라운드 발차기 시간(초)」) 동안 연속 발차기. 가장 많이 찬 아이가 100점, 나머지는 횟수에 비례합니다. 제미타 센서로 셀 수 있습니다.',
               '3라운드 격파: 정한 시간(「3라운드 격파 시간(초)」, 처음 20초) 동안 깨뜨린 송판 수. 가장 많이 깬 아이가 100점, 나머지는 장 수에 비례합니다. 시간이 끝나면 저절로 마감됩니다.',
               '세 라운드를 더한 점수(300점 만점)로 우승을 정합니다.',
               '합계가 같으면 3라운드 격파 점수가 높은 아이가, 그것도 같으면 2라운드 발차기 점수가 높은 아이가 이깁니다.'],
         'tip': '2·3라운드 횟수는 레인 버튼 · 심판 폰 · 센서로 넣고, 확정 전에는 숫자를 직접 고칠 수 있습니다. 전광판에 라운드별 점수와 합계가 보입니다.'},
  'en': {'t': '3-round final', 'lead': 'In Hero Run, for formats with a final (tournament, cut-off + tournament, group mode Champions), turn on “🏆 3-round final”.',
         's': ['Round 1 Obstacle Run: crawl · jump · come back. Winner 100, minus 10 for every second behind (never below 0).',
               'Round 2 Speed Kicks: kick for the set time. Most kicks = 100, others in proportion. Zemita sensors can count.',
               'Round 3 Board Break: boards broken in the set time (default 20 s). Most boards = 100, others in proportion. Ends by itself when time is up.',
               'The best total out of 300 wins.',
               'On a tie the higher board-break score wins, then the higher kick score.'],
         'tip': 'Enter counts with lane buttons, judge phones or sensors; you can correct numbers before confirming. The board shows each round’s score and the total.'}}

XP = {'id': 'xp', 'img': [],
  'ko': {'t': '히어로 레벨 · 히어로 카드', 'lead': '「설정」의 「히어로 레벨 · 히어로 카드」 칸입니다.',
         's': ['경험치 · 레벨업 켜기: 대회에 나올 때마다 경험치가 쌓이고, 레벨이 오르면 히어로의 갑옷 · 망토 · 헬멧 장식이 바뀝니다.',
               '경험치: 참가 +10 · 1등 +30 · 2등 +20 · 3등 +10 · 신기록 +20 · 킥 배틀 발차기 1회 +1 (최대 40).',
               '경험치는 이 노트북에 이름 + 소속으로 저장됩니다. 「경험치 내보내기」 파일로 다른 노트북에 「경험치 불러오기」를 할 수 있습니다.',
               '히어로 카드 인쇄: 아이마다 레벨과 히어로가 그려진 카드를 인쇄합니다.'],
         'tip': '여러 노트북으로 대회를 하면 끝난 뒤 경험치를 한 노트북으로 모아 두세요.'},
  'en': {'t': 'Hero levels · hero cards', 'lead': 'The “Hero levels · hero cards” card in Setup.',
         's': ['Turn on XP & level-up: XP builds every event; higher levels change the hero’s armour, cape and helmet.',
               'XP: entry +10 · 1st +30 · 2nd +20 · 3rd +10 · record +20 · each battle kick +1 (max 40).',
               'XP is saved on this laptop by name + team. Export it and import on another laptop.',
               'Print hero cards with each child’s level and hero.'],
         'tip': 'With several laptops, gather the XP on one laptop after the event.'}}

RUN = textonly(H1MAN['run'],
    {'lead': '「경행 진행」 탭에서 조를 하나씩 뜁니다.'.replace('경행', '경기'), 'h1': '① 경기 중', 'h2': '② 모두 도착한 뒤'},
    {'lead': 'Run heats one by one in Run Event.', 'h1': '① During a run', 'h2': '② After everyone finished'})
ROUND = textonly(H1MAN['round'],
    {'tip': '결승에서는 「⚡ 파워업」 버튼으로 전광판 연출을 띄울 수 있습니다. 챔피언이 정해지면 노란 띠에 「다음 부문」 버튼이 나옵니다. 결승 3라운드는 따로 단원이 있습니다.'},
    {'tip': 'In the final, “⚡ Power up” plays the finale effect. When a champion is decided the bar offers the next division. See also “3-round final”.'})
JUDGE = textonly(H1MAN['judge'],
    {'h1': '① 연결하기', 'h2': '② 심판 폰 화면',
     's2': H1MAN['judge']['ko']['s2'] + ['킥 배틀 · 결승 2·3라운드에서는 「발차기 +1」(또는 격파 +1)로 횟수를 넣습니다.']},
    {'h1': '① Connecting', 'h2': '② The judge phone',
     's2': H1MAN['judge']['en']['s2'] + ['In Kick Battle and final rounds 2–3, tap “Kick +1” (or board +1) to count.']})
FAQ = json.loads(json.dumps(H1MAN['faq']))
FAQ['ko']['faq'].insert(5, ['발차기 센서가 연결이 안 돼요', '크롬(노트북 · 안드로이드)에서 열었는지, 노트북 블루투스가 켜져 있는지 보세요. 센서를 한 번 차서 깨운 뒤 「연결」을 다시 누르세요.'])
FAQ['en']['faq'].insert(5, ['A kick sensor won’t connect', 'Use Chrome on a laptop or Android with Bluetooth on. Kick the sensor once to wake it, then press Connect again.'])

H2MAN = [START, GAMES, textonly(H1MAN['setup']), textonly(H1MAN['roster']), textonly(H1MAN['keys']),
         KICK, F3, COMM, KO, DESIGN, XP, textonly(H1MAN['data']), RUN, ROUND,
         textonly(H1MAN['board']), JUDGE, FAQ]

hman = 'const HMAN=[\n' + ',\n'.join(' ' + js(x) for x in H2MAN) + '];\n\nlet MAN=null;\n'
fns = grab(h1, 'function manOpen(', '\n', ) + '\n' + grab(h1, 'function manClose(', '\n') + '\n' + grab(h1, 'function manDraw(', "const a=ov.querySelector('.manbody');if(a)a.scrollTop=0}") + "const a=ov.querySelector('.manbody');if(a)a.scrollTop=0}\n"
css = grab(h1, '/* ===== 사용 방법 ===== */', '\n', ) + '\n'
a = h1.index('/* ===== 사용 방법 ===== */')
b = h1.index('@media (max-width:760px){.manwrap', a)
b = h1.index('\n', b) + 1
css = h1[a:b]

# CSS: 스킨 블록 앞
s2 = s2.replace('/* SKINS:START */', css + '/* SKINS:START */', 1)
# 글자
s2 = s2.replace("data:'데이터',newEv:", "data:'데이터',manBtn:'사용 방법',manHint:'처음 쓰시나요? 사용 방법을 단계별로 볼 수 있습니다. 경기 종류 · 킥 배틀 · 결승 3라운드 · 왕중왕전 설명도 있습니다.',manTitle:'태권 히어로 2 사용 방법',newEv:", 1)
s2 = s2.replace("data:'Data',newEv:", "data:'Data',manBtn:'How to use',manHint:'New here? See the step-by-step guide, including game types, Kick Battle, the 3-round final and the Champions round.',manTitle:'Taekwon Heroes 2 guide',newEv:", 1)
assert s2.count("manTitle:") == 2
# 머리 단추 (전광판 새 창 다음)
anchor = '<a class="link" data-act="openBoard"'
i = s2.index(anchor); j = s2.index('\n', i) + 1
s2 = s2[:j] + '''    <button class="licchip manchip" data-act="manOpen" title="${esc(t('manBtn'))}" aria-label="${esc(t('manBtn'))}">📖<span class="mant"> ${esc(t('manBtn'))}</span></button>\n''' + s2[j:]
# 설정 첫 화면 안내
old = "function viewSetup(){\n  return`\n"
assert s2.count(old) == 1
s2 = s2.replace(old, old + '''  <div class="manhint"><span>📖 ${esc(t('manHint'))}</span><button class="btn gold" data-act="manOpen">${esc(t('manBtn'))}</button></div>\n''')
# 이벤트
assert s2.count("case'copy':") == 1
s2 = s2.replace("case'copy':", "case'manOpen':manOpen();break;case'manClose':manClose();break;case'manGo':manOpen(v);break;\n    case'copy':", 1)
# Esc
old = "  if(e.key==='Escape'&&tab==='board'&&learn==null){setTab('run');return}"
assert s2.count(old) == 1
s2 = s2.replace(old, "  if(e.key==='Escape'&&MAN){manClose();return}\n" + old)
old = "case'lang':S.lang=v;commit();break;"
assert s2.count(old) == 1
s2 = s2.replace(old, "case'lang':S.lang=v;commit();if(MAN)manDraw();break;")
# HMAN + 함수: viewSetup 앞
s2 = s2.replace('function viewSetup(){', hman + fns + 'function viewSetup(){', 1)
open(H2, 'w', encoding='utf-8').write(s2)
print('hero2 manual:', [x['id'] for x in H2MAN])
