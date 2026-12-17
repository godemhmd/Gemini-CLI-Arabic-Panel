import http.server, socketserver, json, subprocess, os, re

WEB_DIR = os.path.dirname(os.path.abspath(__file__))
CFG_FILE = os.path.join(WEB_DIR, "provider.json")
ansi = re.compile(r"\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")

def restart_gemini():
    proxy_url = "http://" + "localhost:8766"
    subprocess.run(["tmux", "kill-session", "-t", "gemini_session"], stderr=subprocess.DEVNULL)
    cmd = f'GOOGLE_GEMINI_BASE_URL="{proxy_url}" GEMINI_API_KEY="local-bridge-active" gemini'
    subprocess.run(["tmux", "new-session", "-d", "-s", "gemini_session", cmd])

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=WEB_DIR, **k)
    def do_GET(self):
        if self.path == "/screen":
            p = subprocess.run(["tmux", "capture-pane", "-t", "gemini_session", "-p", "-S", "-120"], capture_output=True, text=True)
            txt = ansi.sub("", p.stdout) if p.returncode == 0 else "جاري تشغيل المحرك بالخلفية..."
            self.send_response(200); self.send_header("Content-Type", "text/plain; charset=utf-8"); self.end_headers()
            self.wfile.write(txt.encode("utf-8"))
        elif self.path == "/cfg":
            cfg = json.load(open(CFG_FILE, encoding="utf-8")) if os.path.exists(CFG_FILE) else {"provider": "ollama", "model": "cybermind-7b:latest"}
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps(cfg).encode("utf-8"))
        else:
            super().do_GET()
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if self.path == "/setprovider":
            cfg = json.load(open(CFG_FILE, encoding="utf-8")) if os.path.exists(CFG_FILE) else {}
            cfg["provider"] = data.get("provider", "ollama")
            cfg["model"] = data.get("model", "cybermind-7b:latest")
            if data.get("key"):
                cfg[f"{cfg['provider']}_key"] = data["key"].strip()
            json.dump(cfg, open(CFG_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            restart_gemini()
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        elif self.path == "/send":
            c, k = data.get("cmd", ""), data.get("is_key", False)
            subprocess.run(["tmux", "send-keys", "-t", "gemini_session"] + ([c] if k else ["-l", c]))
            if not k and data.get("enter", True): subprocess.run(["tmux", "send-keys", "-t", "gemini_session", "Enter"])
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass

socketserver.ThreadingTCPServer(("127.0.0.1", 8765), H).serve_forever()
