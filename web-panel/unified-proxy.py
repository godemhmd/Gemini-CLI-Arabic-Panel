import http.server, socketserver, json, urllib.request, urllib.error, os

PORT = 8766
CFG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "provider.json")

def get_cfg():
    if os.path.exists(CFG_FILE):
        try: return json.load(open(CFG_FILE, encoding="utf-8"))
        except Exception: pass
    return {"provider": "ollama", "model": "cybermind-7b:latest", "gemini_key": "", "github_key": "", "openrouter_key": ""}

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8")
        cfg = get_cfg()
        prov = cfg.get("provider", "ollama")

        if prov == "gemini":
            key = cfg.get("gemini_key", "") or os.environ.get("GEMINI_API_KEY", "")
            sep = "&" if "?" in self.path else "?"
            host = "https://" + "https://googleapis.com"
            url = f"{host}{self.path}{sep}key={key}"
            req = urllib.request.Request(url, data=raw.encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    body = r.read()
                    self.send_response(r.status); self.send_header("Content-Type", "application/json"); self.end_headers()
                    self.wfile.write(body)
            except urllib.error.HTTPError as e:
                self.send_response(e.code); self.end_headers(); self.wfile.write(e.read())
            return

        body_json = json.loads(raw)
        messages = []
        sys_inst = body_json.get("systemInstruction", {}).get("parts", [])
        if sys_inst:
            messages.append({"role": "system", "content": " ".join(p.get("text", "") for p in sys_inst)})
        for c in body_json.get("contents", []):
            role = "assistant" if c.get("role") == "model" else "user"
            text = "\n".join(p.get("text", "") for p in c.get("parts", []) if "text" in p)
            if text: messages.append({"role": role, "content": text})

        if prov == "ollama":
            url = "http://" + "localhost:11434/v1/chat/completions"
            headers = {"Content-Type": "application/json"}
            model = cfg.get("model") or "cybermind-7b:latest"
        elif prov == "github":
            url = "https://" + "https://azure.com"
            headers = {"Content-Type": "application/json", "Authorization": f"Bearer {cfg.get('github_key', '')}"}
            model = cfg.get("model") or "gpt-4o-mini"
        else:
            url = "https://" + "openrouter.ai/api/v1/chat/completions"
            headers = {"Content-Type": "application/json", "Authorization": f"Bearer {cfg.get('openrouter_key', '')}"}
            model = cfg.get("model") or "meta-llama/llama-3.3-70b-instruct:free"

        payload = json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                res = json.loads(r.read().decode("utf-8"))
                reply = res["choices"][0]["message"]["content"]
                gem_res = {"candidates": [{"content": {"parts": [{"text": reply}], "role": "model"}, "finishReason": "STOP"}]}
                out = json.dumps(gem_res, ensure_ascii=False).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers()
                self.wfile.write(out)
        except Exception as e:
            err = json.dumps({"error": {"message": str(e), "code": 500}}).encode("utf-8")
            self.send_response(500); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(err)

    def log_message(self, *a): pass

socketserver.ThreadingTCPServer(("127.0.0.1", PORT), ProxyHandler).serve_forever()
