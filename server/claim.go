// v1.8.82 공유 코트(조 잡기): 모든 코트가 같은 명단을 갖고, 코트에서 조를 골라 진행합니다.
//   - 본부가 「누가 어느 조를 잡았는지」를 한 곳에서 정합니다 (먼저 잡은 코트가 그 조를 가짐).
//   - 코트 노트북: /api/claim → 본부 노트북 /api/hq/claim 으로 넘김 (본부가 이 코트를 부를 때 알려 준 주소).
//   - 본부 연결이 끊기면 새 조를 잡을 수 없습니다 (이미 잡은 조는 코트에서 계속 진행).
package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"sync"
	"time"
)

type claimEntry struct {
	Court string `json:"court"`
	St    string `json:"st"` // run | done
	At    int64  `json:"at"`
}

type claimTable struct {
	Divs   []string               `json:"divs,omitempty"` // 본부가 공유로 보낸 조 이름 (현황판)
	Claims map[string]*claimEntry `json:"claims"`
	Assign map[string]string      `json:"assign,omitempty"` // v1.9.11 조마다 맡은 코트 (본부가 정함 · 옮기면 바로 바뀜)
	At     int64                  `json:"at"`
}

type claimReq struct {
	App    string            `json:"app"`
	Div    string            `json:"div"`
	Op     string            `json:"op"` // claim | release | done | list | add | reset
	Court  string            `json:"court"`
	Force  bool              `json:"force,omitempty"`
	Divs   []string          `json:"divs,omitempty"`
	Assign map[string]string `json:"assign,omitempty"`
	Fresh  bool              `json:"fresh,omitempty"` // v1.9.14 새 명단(홈페이지에서 새로 받음) → 예전에 잡은 조(어제 시험 등)를 모두 지움
}

var claimMu sync.Mutex

func claimKey(app string) string { return "claims/" + app }

func loadClaims(app string) claimTable {
	t := claimTable{Claims: map[string]*claimEntry{}}
	s := stores["hq"]
	if s == nil {
		return t
	}
	s.mu.Lock()
	b := s.docs[claimKey(app)]
	s.mu.Unlock()
	if len(b) > 2 {
		_ = json.Unmarshal(b, &t)
	}
	if t.Claims == nil {
		t.Claims = map[string]*claimEntry{}
	}
	return t
}

func saveClaims(app string, t claimTable) {
	if s := stores["hq"]; s != nil {
		t.At = time.Now().UnixMilli()
		s.setDoc(claimKey(app), t)
	}
}

// 본부: 조 잡기·놓기·끝남
func handleHQClaim(w http.ResponseWriter, r *http.Request) {
	if getConfig().Role != "hq" {
		writeJSON(w, 400, map[string]any{"error": "이 노트북이 「본부」가 아닙니다"})
		return
	}
	if r.Method == http.MethodGet {
		app := r.URL.Query().Get("app")
		if !validApp(app) {
			writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
			return
		}
		claimMu.Lock()
		t := loadClaims(app)
		claimMu.Unlock()
		writeJSON(w, 200, map[string]any{"ok": true, "table": t})
		return
	}
	var q claimReq
	if err := readBody(r, 1<<20, &q); err != nil || !validApp(q.App) {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	q.Div = strings.TrimSpace(q.Div)
	claimMu.Lock()
	defer claimMu.Unlock()
	t := loadClaims(q.App)
	now := time.Now().UnixMilli()
	switch q.Op {
	case "list", "add": // 본부 경기 앱이 공유 명단을 보낼 때 조 이름을 알려 줌
		if q.Op == "list" {
			t.Divs = nil
			// v1.9.14 어제 시험 때 잡은 조가 남아 있으면 오늘 그 조가 엉뚱한 코트로 감 → 새 명단이면 모두 지우고, 아니어도 14시간 넘은 것은 지움
			if q.Fresh {
				t.Claims = map[string]*claimEntry{}
			}
			for d, c := range t.Claims {
				if c == nil || now-c.At > 14*3600*1000 {
					delete(t.Claims, d)
				}
			}
		}
		seen := map[string]bool{}
		for _, d := range t.Divs {
			seen[d] = true
		}
		for _, d := range q.Divs {
			d = strings.TrimSpace(d)
			if d != "" && !seen[d] {
				seen[d] = true
				t.Divs = append(t.Divs, d)
			}
		}
		if q.Op == "list" && q.Assign != nil {
			t.Assign = map[string]string{}
		}
		if q.Assign != nil {
			if t.Assign == nil {
				t.Assign = map[string]string{}
			}
			for d, c := range q.Assign {
				if d = strings.TrimSpace(d); d != "" && validCourt(c) {
					t.Assign[d] = c
				}
			}
		}
	case "assign": // 느린 코트의 조를 다른 코트로 옮김 (아직 시작 안 한 조 · force 면 그 코트가 잡은 것도 풂)
		if q.Div == "" || !validCourt(q.Court) {
			writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
			return
		}
		if c := t.Claims[q.Div]; c != nil && c.Court != q.Court {
			if c.St == "done" || !q.Force {
				msg := c.Court + "코트가 이미 이 조를 시작했습니다"
				if c.St == "done" {
					msg = c.Court + "코트에서 이미 끝난 조입니다"
				}
				writeJSON(w, 409, map[string]any{"error": msg, "table": t})
				return
			}
			delete(t.Claims, q.Div)
		}
		if t.Assign == nil {
			t.Assign = map[string]string{}
		}
		t.Assign[q.Div] = q.Court
	case "reset":
		t = claimTable{Claims: map[string]*claimEntry{}}
	case "claim":
		if q.Div == "" || !validCourt(q.Court) {
			writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
			return
		}
		if c := t.Claims[q.Div]; c != nil && c.Court != q.Court && !q.Force {
			msg := c.Court + "코트가 이미 이 조를 진행하고 있습니다"
			if c.St == "done" {
				msg = c.Court + "코트에서 이미 끝난 조입니다"
			}
			writeJSON(w, 409, map[string]any{"error": msg, "table": t})
			return
		}
		if c := t.Claims[q.Div]; c == nil || c.Court != q.Court {
			t.Claims[q.Div] = &claimEntry{Court: q.Court, St: "run", At: now}
		}
	case "release":
		if c := t.Claims[q.Div]; c != nil {
			if c.Court != q.Court && !q.Force {
				writeJSON(w, 409, map[string]any{"error": c.Court + "코트가 잡은 조입니다", "table": t})
				return
			}
			delete(t.Claims, q.Div)
		}
	case "done", "undone":
		if c := t.Claims[q.Div]; c != nil && (c.Court == q.Court || q.Force) {
			if q.Op == "done" {
				c.St = "done"
			} else {
				c.St = "run"
			}
			c.At = now
		}
	default:
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	saveClaims(q.App, t)
	writeJSON(w, 200, map[string]any{"ok": true, "table": t})
}

// ---------------- 코트: 본부로 넘기기 ----------------

var (
	hqPortMu sync.Mutex
	hqPortOf = map[string]string{} // 본부 IP → 포트 (본부가 /api/hqfeed?hqport= 로 알려 줌)
	hqPortAt = map[string]time.Time{}
	claimCMu sync.Mutex
	claimC   = map[string]json.RawMessage{} // app → 마지막으로 받은 표
)

func noteHQPort(r *http.Request) {
	p := r.URL.Query().Get("hqport")
	if p == "" || len(p) > 5 {
		return
	}
	h := r.RemoteAddr
	if i := strings.LastIndex(h, ":"); i > 0 {
		h = h[:i]
	}
	h = strings.Trim(h, "[]")
	if h == "" {
		return
	}
	hqPortMu.Lock()
	hqPortOf[h] = p
	hqPortAt[h] = time.Now()
	hqPortMu.Unlock()
}

// 지금 이 코트를 부르는 본부 주소 (가장 최근)
func hqAddrNow() string {
	hqPortMu.Lock()
	defer hqPortMu.Unlock()
	var best string
	var bt time.Time
	for h, t := range hqPortAt {
		if time.Since(t) < 15*time.Second && t.After(bt) {
			best, bt = h, t
		}
	}
	if best == "" {
		return ""
	}
	p := hqPortOf[best]
	if best == "::1" {
		best = "127.0.0.1"
	}
	if strings.Contains(best, ":") {
		best = "[" + best + "]"
	}
	return best + ":" + p
}

func handleClaim(w http.ResponseWriter, r *http.Request) {
	c := getConfig()
	app := r.URL.Query().Get("app")
	var q claimReq
	if r.Method == http.MethodPost {
		if err := readBody(r, 1<<16, &q); err != nil {
			writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
			return
		}
		app = q.App
	}
	if !validApp(app) {
		writeJSON(w, 400, map[string]any{"error": "invalid_argument"})
		return
	}
	cached := func() json.RawMessage {
		claimCMu.Lock()
		defer claimCMu.Unlock()
		if len(claimC[app]) <= 2 { // v1.9.14 코트 프로그램을 다시 켜도 마지막으로 받은 표(맡은 조·잡은 조)를 씀
			if s := stores["hq"]; s != nil {
				if b := s.rawDoc("claimcache/" + app); len(b) > 2 {
					claimC[app] = b
				}
			}
		}
		return claimC[app]
	}
	if c.Role != "court" {
		writeJSON(w, 200, map[string]any{"ok": false, "online": false, "court": c.Court, "error": "이 노트북이 코트로 정해져 있지 않습니다"})
		return
	}
	addr := hqAddrNow()
	if addr == "" {
		writeJSON(w, 200, map[string]any{"ok": false, "online": false, "court": c.Court, "table": json.RawMessage(nonEmpty(cached())), "error": "본부 노트북과 연결되어 있지 않습니다"})
		return
	}
	var req *http.Request
	ctx, cancel := context.WithTimeout(context.Background(), 2500*time.Millisecond)
	defer cancel()
	if r.Method == http.MethodPost {
		q.Court = c.Court
		if q.Op == "list" || q.Op == "reset" || q.Op == "add" {
			writeJSON(w, 403, map[string]any{"error": "본부에서만 할 수 있습니다"})
			return
		}
		b, _ := json.Marshal(q)
		req, _ = http.NewRequestWithContext(ctx, "POST", "http://"+addr+"/api/hq/claim", bytes.NewReader(b))
		req.Header.Set("Content-Type", "application/json")
	} else {
		req, _ = http.NewRequestWithContext(ctx, "GET", fmt.Sprintf("http://%s/api/hq/claim?app=%s", addr, app), nil)
	}
	resp, err := (&http.Client{Timeout: 2500 * time.Millisecond}).Do(req)
	if err != nil {
		writeJSON(w, 200, map[string]any{"ok": false, "online": false, "court": c.Court, "table": json.RawMessage(nonEmpty(cached())), "error": "본부 노트북에 연결하지 못했습니다"})
		return
	}
	body, _ := io.ReadAll(io.LimitReader(resp.Body, 4<<20))
	resp.Body.Close()
	var out struct {
		Ok    bool            `json:"ok"`
		Error string          `json:"error"`
		Table json.RawMessage `json:"table"`
	}
	_ = json.Unmarshal(body, &out)
	if len(out.Table) > 2 {
		claimCMu.Lock()
		chg := !bytes.Equal(claimC[app], out.Table)
		claimC[app] = out.Table
		claimCMu.Unlock()
		if s := stores["hq"]; s != nil && chg {
			s.setDoc("claimcache/"+app, out.Table)
		}
	}
	writeJSON(w, 200, map[string]any{"ok": resp.StatusCode == 200 && out.Ok, "online": true, "court": c.Court, "table": json.RawMessage(nonEmpty(out.Table)), "error": out.Error})
}

// 본부: 모든 코트가 보낸 결과 (본부 노트북의 경기 앱이 왕중왕전 우승자를 모을 때)
func handleHQCourtResults(w http.ResponseWriter, r *http.Request) {
	app := r.URL.Query().Get("app")
	if getConfig().Role != "hq" || !validApp(app) {
		writeJSON(w, 400, map[string]any{"error": "본부 노트북에서만 됩니다"})
		return
	}
	type one struct {
		Court   string          `json:"court"`
		Online  bool            `json:"online"`
		Results json.RawMessage `json:"results"`
	}
	out := []one{}
	hqMu.Lock()
	for _, c := range courts {
		var m map[string]struct {
			Results json.RawMessage `json:"results"`
		}
		if json.Unmarshal(c.lastFeed, &m) != nil {
			continue
		}
		if x, ok := m[app]; ok && len(x.Results) > 2 {
			out = append(out, one{c.court, c.online, x.Results})
		}
	}
	hqMu.Unlock()
	writeJSON(w, 200, map[string]any{"ok": true, "courts": out})
}
