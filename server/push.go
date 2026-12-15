// 본부 → 코트 노트북 명단 보내기 (와이파이)
//   - 본부 노트북의 경기 앱(코트 나누기)이 /api/hq/push 로 「A코트 · 품새 · 명단」을 보내면
//     본부 프로그램이 찾아 둔 A코트 노트북의 /api/inbox 로 그대로 넘깁니다.
//   - 코트 노트북은 받은 명단을 그 종목 앱의 inbox/roster 문서로 저장 → 운영석에 「본부에서 명단이 왔습니다」가 뜨고
//     운영자가 「가져오기」를 눌러야 실제 명단에 들어갑니다 (실수로 덮어쓰지 않게).
package main

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"net/http"
	"regexp"
	"strings"
	"time"
)

type pushMsg struct {
	Court string            `json:"court"`
	App   string            `json:"app"`
	Name  string            `json:"name"`
	From  string            `json:"from"`
	Divs  int               `json:"divs"`
	Rows  json.RawMessage   `json:"rows"`
	At    int64             `json:"at"`
	Move  *moveInfo         `json:"move,omitempty"`
	Sim   bool              `json:"sim,omitempty"`   // 운영표 「가상 경기」: 코트 앱이 묻지 않고 명단을 바꾸고 가상 심판으로 진행
	Times map[string]string `json:"times,omitempty"` // v1.4.61 부문마다 예상 시작 시각 (운영표) → 코트 첫 화면 오전·오후
	// v1.4.84 홈페이지에서 추첨한 순서로 온 명단 → 코트 앱에서 「랜덤 추첨」 잠금
	HomeDraw bool `json:"homeDraw,omitempty"`
	// v1.8.82 공유 코트: 모든 코트에 같은 명단 (코트에서 조를 골라 진행) · Add=기존 명단에 더하기 (왕중왕전)
	Shared bool `json:"shared,omitempty"`
	Add    bool `json:"add,omitempty"`
	// v1.8.90 공유 코트: 조마다 본부가 정한 기본 코트 (그 코트가 먼저 진행 · 다른 코트도 골라서 먼저 할 수 있음)
	Assign map[string]string `json:"assign,omitempty"`
}

// 부문 옮기기로 온 명단 (받는 코트가 「추가」로 넣음)
type moveInfo struct {
	ID   string `json:"id"`
	From string `json:"from"`
	Div  string `json:"div"`
}

func validApp(k string) bool {
	for _, a := range apps {
		if a.Key == k {
			return true
		}
	}
	return false
}

// 본부: 코트 노트북으로 넘기기
func handleHQPush(w http.ResponseWriter, r *http.Request) {
	if getConfig().Role != "hq" {
		writeJSON(w, 400, map[string]any{"error": "이 노트북이 「본부」가 아닙니다. 본부 노트북에서 보내 주세요"})
		return
	}
	var m pushMsg
	if err := readBody(r, 8<<20, &m); err != nil || !validCourt(m.Court) || !validApp(m.App) || len(m.Rows) < 2 {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	hqMu.Lock()
	addr := ""
	for a, c := range courts {
		if c.court == m.Court && c.online {
			addr = a
			break
		}
	}
	hqMu.Unlock()
	if addr == "" {
		writeJSON(w, 404, map[string]any{"error": m.Court + "코트 노트북을 찾지 못했습니다. 그 노트북에서 현장 프로그램이 「" + m.Court + "코트」로 켜져 있고 같은 와이파이인지 확인해 주세요"})
		return
	}
	m.At = time.Now().UnixMilli()
	if m.From == "" {
		m.From = "본부"
	}
	b, _ := json.Marshal(m)
	ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
	defer cancel()
	req, _ := http.NewRequestWithContext(ctx, "POST", "http://"+addr+"/api/inbox", bytes.NewReader(b))
	req.Header.Set("Content-Type", "application/json")
	resp, err := (&http.Client{Timeout: 8 * time.Second}).Do(req)
	if err != nil {
		writeJSON(w, 502, map[string]any{"error": m.Court + "코트 노트북에 보내지 못했습니다 (연결 끊김)"})
		return
	}
	body, _ := io.ReadAll(io.LimitReader(resp.Body, 1<<16))
	resp.Body.Close()
	if resp.StatusCode != 200 {
		var e map[string]any
		_ = json.Unmarshal(body, &e)
		msg := m.Court + "코트 노트북이 받지 않았습니다"
		if s, ok := e["error"].(string); ok && s != "" {
			msg = s
		}
		writeJSON(w, 502, map[string]any{"error": msg})
		return
	}
	writeJSON(w, 200, map[string]any{"ok": true, "addr": addr, "court": m.Court})
}

// 코트: 본부가 보낸 명단 받기
func handleInbox(w http.ResponseWriter, r *http.Request) {
	var m pushMsg
	if err := readBody(r, 8<<20, &m); err != nil || !validApp(m.App) || len(m.Rows) < 2 {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	c := getConfig()
	if c.Role == "court" && m.Court != "" && m.Court != c.Court {
		writeJSON(w, 409, map[string]any{"error": "이 노트북은 " + c.Court + "코트입니다 (" + m.Court + "코트 명단을 받지 않음)"})
		return
	}
	s := stores[m.App]
	if s == nil {
		writeJSON(w, 404, map[string]any{"error": "앱을 찾지 못했습니다"})
		return
	}
	if m.At == 0 {
		m.At = time.Now().UnixMilli()
	}
	if c.Mode == "live" {
		m.Sim = false // v1.4.82 실제 대회 모드에서는 「가상 경기용」 명단도 일반 명단처럼 (묻고 나서 바꿈)
	}
	if m.Move != nil && m.Move.ID != "" {
		s.setDoc("inbox/mvin_"+m.Move.ID, map[string]any{"court": m.Court, "app": m.App, "from": m.From, "divs": m.Divs, "rows": m.Rows, "at": m.At, "done": false, "move": m.Move})
		writeJSON(w, 200, map[string]any{"ok": true})
		return
	}
	s.setDoc("inbox/roster", map[string]any{"court": m.Court, "app": m.App, "name": m.Name, "from": m.From, "divs": m.Divs, "rows": m.Rows, "at": m.At, "done": false, "sim": m.Sim, "homeDraw": m.HomeDraw, "shared": m.Shared, "add": m.Add, "assign": m.Assign})
	if len(m.Times) > 0 {
		s.setDoc("hq/times", map[string]any{"at": m.At, "times": m.Times})
	}
	writeJSON(w, 200, map[string]any{"ok": true})
}

// ---------------- 가상 경기 (운영표 시험 운영) ----------------
//   본부: /api/hq/sim {on,speed} → 연결된 모든 코트 노트북의 /api/inbox/sim 으로 넘김
//   코트: 품새·격파·겨루기 앱 저장소에 sim/main 문서를 씀 → 운영석 화면의 가상 심판이 켜지고 꺼짐

type simMsg struct {
	On    bool    `json:"on"`
	Speed float64 `json:"speed"`
	At    int64   `json:"at"`
	Reset int64   `json:"reset,omitempty"` // v1.4.54 가상 경기 초기화 (점수·결과를 지우고 처음부터)
	Pre   bool    `json:"pre,omitempty"`   // v1.7.5 「경기 전 기록 지우기」: 실제 대회 모드에서도 됨 · 실제 점수가 하나라도 있는 코트는 지우지 않음
}

// 실제 심판 점수(가상 경기 표시가 없는 점수)가 하나라도 있는지
func hasRealScores() bool {
	for k, s := range stores {
		if s == nil || k == "hq" {
			continue
		}
		s.mu.Lock()
		for p, raw := range s.docs {
			if strings.HasPrefix(p, "scores/") && len(raw) > 4 && !bytes.Contains(raw, []byte(`"sim":true`)) {
				s.mu.Unlock()
				return true
			}
		}
		s.mu.Unlock()
	}
	return false
}

func handleHQSim(w http.ResponseWriter, r *http.Request) {
	if getConfig().Role != "hq" {
		writeJSON(w, 400, map[string]any{"error": "이 노트북이 「본부」가 아닙니다"})
		return
	}
	var m simMsg
	if err := readBody(r, 4096, &m); err != nil {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	m.At = time.Now().UnixMilli()
	if m.Pre {
		m.On = false
		if m.Reset == 0 {
			m.Reset = m.At
		}
	}
	if m.Reset > 0 && !m.Pre {
		go cleanCerts(true) // 본부에 모인 가상 경기 상장 파일도 지움
		tidyStores(true)
	}
	type tgt struct{ addr, court string }
	var list []tgt
	hqMu.Lock()
	res := map[string]string{}
	for a, c := range courts {
		if c.online {
			list = append(list, tgt{a, c.court})
		} else if c.court != "" && res[c.court] == "" {
			res[c.court] = "끊김" // v1.4.71 끊긴 코트도 알려 줌 (어느 코트가 안 되는지 보이게)
		}
	}
	hqMu.Unlock()
	nOK := 0
	for _, t := range list {
		if _, err := postJSON(t.addr, "/api/inbox/sim", m, 5*time.Second); err != nil {
			res[t.court] = err.Error()
		} else {
			res[t.court] = "ok"
			nOK++
		}
	}
	if m.Pre && nOK > 0 {
		go cleanCerts(true) // 본부에 모인 가상 경기 상장 파일도 지움
		tidyStores(true)
	}
	writeJSON(w, 200, map[string]any{"ok": true, "courts": res})
}

func handleInboxSim(w http.ResponseWriter, r *http.Request) {
	var m simMsg
	if err := readBody(r, 4096, &m); err != nil {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	if m.At == 0 {
		m.At = time.Now().UnixMilli()
	}
	if getConfig().Mode == "live" {
		m.On = false // v1.4.82 실제 대회 모드에서는 가상 경기를 켜지 않음
		if m.Reset > 0 && !m.Pre {
			m.Reset = 0 // 실제 대회 모드: 「경기 전 기록 지우기」로만 지움
		}
	}
	if m.Pre && hasRealScores() {
		writeJSON(w, 409, map[string]any{"error": "실제 경기 점수가 있어 지우지 않았습니다"})
		return
	}
	for _, a := range apps {
		if a.Key == "kyorugi" { // v1.4.71 가상 경기는 품새·격파만 (겨루기 화면에 「가상 경기」가 뜨지 않게)
			continue
		}
		if s := stores[a.Key]; s != nil {
			s.setDoc("sim/main", map[string]any{"on": m.On, "speed": m.Speed, "at": m.At, "from": "본부", "reset": m.Reset})
		}
	}
	if m.Reset > 0 {
		tidyStores(true)    // 가상 경기 기록(경기 기록·호출 기록)도 지움
		go cleanCerts(true) // 가상 경기 상장 파일(크기가 큼)도 지움
		for _, a := range apps {
			if s := stores[a.Key]; s != nil {
				zeroBoard(s, m.At)
			}
		}
	}
	writeJSON(w, 200, map[string]any{"ok": true})
}

// ---------------- 대기실 연결: 출석·불참·추가 대기 → 코트 운영석 ----------------
//   대기실 휴대폰(본부 화면) → 본부 /api/hq/tocourt {court, app, kind:"att"|"note", id, doc}
//   → 코트 /api/inbox/room → 그 앱 저장소 hqatt/<id> · hqnote/<id> (app 이 비면 모든 앱)

type roomFwd struct {
	Court string         `json:"court"`
	App   string         `json:"app"`
	Kind  string         `json:"kind"`
	ID    string         `json:"id"`
	Doc   map[string]any `json:"doc"`
}

var roomIDRe = regexp.MustCompile(`^[A-Za-z0-9_-]{1,80}$`)

func (m *roomFwd) ok() bool {
	return (m.Kind == "att" || m.Kind == "note" || m.Kind == "tog") && roomIDRe.MatchString(m.ID) && m.Doc != nil && (m.App == "" || validApp(m.App))
}

func handleHQToCourt(w http.ResponseWriter, r *http.Request) {
	if getConfig().Role != "hq" {
		writeJSON(w, 400, map[string]any{"error": "이 노트북이 「본부」가 아닙니다"})
		return
	}
	var m roomFwd
	if err := readBody(r, 1<<20, &m); err != nil || !validCourt(m.Court) || !m.ok() {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	hqMu.Lock()
	addr := ""
	for a, c := range courts {
		if c.court == m.Court && c.online {
			addr = a
			break
		}
	}
	hqMu.Unlock()
	if addr == "" {
		writeJSON(w, 404, map[string]any{"error": m.Court + "코트 노트북과 연결되어 있지 않습니다"})
		return
	}
	if _, err := postJSON(addr, "/api/inbox/room", m, 5*time.Second); err != nil {
		writeJSON(w, 502, map[string]any{"error": m.Court + "코트 노트북에 보내지 못했습니다"})
		return
	}
	writeJSON(w, 200, map[string]any{"ok": true})
}

func handleInboxRoom(w http.ResponseWriter, r *http.Request) {
	var m roomFwd
	if err := readBody(r, 1<<20, &m); err != nil || !m.ok() {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	col := "hqatt/"
	if m.Kind == "note" {
		col = "hqnote/"
	} else if m.Kind == "tog" {
		col = "hqtog/" // v1.6.0 같이 경기하기 묶음
	}
	for _, a := range apps {
		if m.App != "" && a.Key != m.App {
			continue
		}
		if s := stores[a.Key]; s != nil {
			s.setDoc(col+m.ID, m.Doc)
		}
	}
	writeJSON(w, 200, map[string]any{"ok": true})
}

// v1.4.55 가상 경기 초기화: 운영석이 열려 있지 않은 종목도 본부 진행 표시(hq/board · hq/results)를 바로 처음으로 돌림.
// 그 종목 운영석이 열리면 sim.js 가 점수를 지우고 진행 상황을 다시 올림.
func zeroBoard(s *Store, at int64) {
	s.mu.Lock()
	raw, ok := s.docs["hq/board"]
	s.mu.Unlock()
	if ok {
		var b map[string]any
		if json.Unmarshal(raw, &b) == nil {
			if dv, ok := b["divs"].([]any); ok {
				for _, x := range dv {
					if d, ok := x.(map[string]any); ok {
						d["done"] = 0
					}
				}
				if len(dv) > 0 {
					if d0, ok := dv[0].(map[string]any); ok {
						b["curDiv"] = d0["name"]
						if t, ok := d0["total"]; ok {
							b["progress"] = map[string]any{"done": 0, "total": t}
						}
					}
				}
			}
			if t, ok := b["totals"].(map[string]any); ok {
				t["doneDivs"] = 0
			}
			b["now"] = nil
			b["next"] = []any{}
			b["at"] = at
			s.setDoc("hq/board", b)
		}
	}
	s.mu.Lock()
	_, okr := s.docs["hq/results"]
	s.mu.Unlock()
	if okr {
		s.setDoc("hq/results", map[string]any{"v": 1, "divs": []any{}, "at": at})
	}
}
