# KICKSTART UP 현장 대회 시스템 — 작업 규칙

## 태권 히어로 앱 (docs/hero, docs/hero2)

1. **기능을 바꾸면 사용 설명서도 같은 커밋에서 고칩니다.**
   - 앱 안 「📖 사용 방법」 창의 내용은 각 앱의 `const HMAN=[ … ]` 배열입니다.
   - 히어로 1(`docs/hero/index.html`)과 히어로 2(`docs/hero2/index.html`) 둘 다 확인합니다. 두 앱에 같은 기능이 있으면 두 설명서를 모두 고칩니다.
   - 한국어(`ko`)와 영어(`en`)를 함께 고칩니다. 화면에 보이는 단추 이름과 똑같이 씁니다.
   - 새 기능이면 단원(`{id, img:[], ko:{t,lead,s,h1?,s2?,h2?,tip?}, en:{…}}`)을 더하고, 경기 방식 목록처럼 기존 단원에 나오는 설명도 맞춥니다.
2. **1타입 CSS를 고치면** `python3 tools/hero_skins.py docs/hero/index.html docs/hero2/index.html` 로 2타입(럭셔리)을 다시 만듭니다.
3. **현장 프로그램 사본을 맞춥니다.** main 에 올릴 때 `server/assets/apps/hero.html`, `hero2.html` 을 docs 판에서 다시 만듭니다
   (`<!doctype html>…<body>` 껍데기와 `</body></html>` 은 빼고, 껍데기 `<style>` 안의 추가 CSS는 맨 위 `<style>`로 남깁니다).
4. **현장 노트북 자동 업데이트**는 main 에서 `server/main.go` 의 version 과 `VERSION` 파일을 함께 올리고 push 해야 일어납니다.
