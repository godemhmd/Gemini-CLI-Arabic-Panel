import http.server, socketserver, json, subprocess, os, re
ansi = re.compile(r"\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=os.path.expanduser("$HOME/Desktop/Gemini-CLI-Arabic-Panel/web-panel"), **k)
    def do_GET(self):
        if self.path == "/screen":
            p = subprocess.run(["tmux","capture-pane","-t","gemini_session","-p","-S","-120"], capture_output=True, text=True)
            txt = ansi.sub("", p.stdout) if p.returncode == 0 else "جاري تشغيل المحرك بالخلفية..."
            self.send_response(200); self.send_header("Content-Type","text/plain; charset=utf-8"); self.end_headers()
            self.wfile.write(txt.encode("utf-8"))
        else: super().do_GET()
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))))
        if self.path == "/setkey":
            key = data.get("key","").strip()
            gdir = os.path.expanduser("~/.gemini")
            os.makedirs(gdir, exist_ok=True)
            open(f"{gdir}/.env","w").write(f"GEMINI_API_KEY=\"{key}\"\n")
            subprocess.run(["tmux","kill-session","-t","gemini_session"])
            subprocess.run(["tmux","new-session","-d","-s","gemini_session","-c",os.path.expanduser("~/Desktop/Sullam-Math-SY"),f"GEMINI_API_KEY=\"{key}\" gemini"])
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        elif self.path == "/send":
            c, k = data.get("cmd",""), data.get("is_key",False)
            subprocess.run(["tmux","send-keys","-t","gemini_session"] + ([c] if k else ["-l",c]))
            if not k and data.get("enter", True): subprocess.run(["tmux","send-keys","-t","gemini_session","Enter"])
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer(("127.0.0.1", 8765), H).serve_forever()