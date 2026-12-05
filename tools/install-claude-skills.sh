#!/usr/bin/env bash
# 클로드 코드 추천 스킬 10가지를 내 컴퓨터(사용자 전체)에 설치합니다.
# 필요한 것: Node.js(npx). 맥/리눅스 터미널 또는 윈도우의 Git Bash에서 실행:
#   bash tools/install-claude-skills.sh
# 윈도우 PowerShell에서는 아래 npx 줄을 한 줄씩 복사해 실행해도 됩니다.
set -u
add() { echo "▶ $*"; npx -y skills add "$@" -g -a claude-code -y || echo "  ⚠ 실패: $1 (나중에 다시 실행해 보세요)"; }

add vercel-labs/skills        --skill find-skills          # 01 스킬을 찾아 설치
add mattpocock/skills         --skill grill-me --skill grilling   # 02 질문으로 계획 다듬기
add blader/humanizer                                       # 03 AI 글투 교정
add JuliusBrussee/caveman     --skill caveman              # 04 답을 짧게
add mattpocock/skills         --skill handoff              # 05 대화를 문서 한 장으로
add vercel-labs/agent-browser --skill agent-browser        # 06 브라우저 대신 조작
add czlonkowski/n8n-skills    --skill '*'                  # 07 n8n 자동화 흐름 짜기 (14개 묶음)
add anthropics/skills         --skill frontend-design      # 08 뻔한 디자인 탈출
add remotion-dev/skills       --skill '*'                  # 09 영상을 코드로 (14개 묶음)
add Clipwing/skills           --skill real-sfx             # 10 진짜 소리 입히기

# 06번은 브라우저 조작 프로그램이 따로 필요합니다.
echo "▶ agent-browser 프로그램 설치"; npm install -g agent-browser && agent-browser install || echo "  ⚠ agent-browser 설치 실패"
echo "완료. Claude Code를 다시 시작하면 스킬이 적용됩니다."
