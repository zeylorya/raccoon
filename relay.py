#!/usr/bin/env python3
"""Local test server for Raccoon. Standard library only.

Put this file in the same folder as raccoon.html, run it, then open
http://127.0.0.1:8787 in your browser. It serves the page and forwards AI
requests to each AI service, so the browser never has to call them directly.

    python relay.py            (or: python3 relay.py)

Optional environment variables:
    PORT       default 8787
Stop it with Ctrl+C.
"""
import os
import re
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAMS = {
    "crax": os.environ.get("UP_CRAX", "https://gpt.crax.lol").rstrip("/"),
    "hms": os.environ.get("UP_HMS", "https://100milionseek.top").rstrip("/"),
}
PORT = int(os.environ.get("PORT", "8787"))
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "raccoon.html")
ROUTE = re.compile(r"^/p/(crax|hms)(/v1/(?:chat/completions|models))$")
LRC = re.compile(r"^/lrc(/api/(?:get|search))$")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


class Handler(BaseHTTPRequestHandler):
    server_version = "RaccoonRelay"

    def log_message(self, fmt, *args):
        print("%s  %s" % (self.command, self.path))

    def _send(self, status, body=b"", ctype="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html", "/raccoon.html"):
            try:
                with open(PAGE, "rb") as f:
                    self._send(200, f.read(), "text/html; charset=utf-8")
            except OSError:
                self._send(404, b"raccoon.html must be in the same folder as relay.py")
            return
        l = LRC.match(path)
        if l:
            return self._lyrics(l.group(1))
        m = ROUTE.match(path)
        if m:
            self._proxy(m, None)
        else:
            self._send(404, b"not found")

    def do_POST(self):
        m = ROUTE.match(self.path.split("?")[0])
        if not m:
            return self._send(404, b"not found")
        n = int(self.headers.get("Content-Length") or 0)
        self._proxy(m, self.rfile.read(n))

    def _lyrics(self, p):
        q = self.path.split("?", 1)[1] if "?" in self.path else ""
        req = urllib.request.Request("https://lrclib.net" + p + "?" + q,
                                     headers={"User-Agent": "RaccoonMusic/1 (local start page)"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                self._send(r.status, r.read(), "application/json")
        except urllib.error.HTTPError as e:
            self._send(e.code, e.read(), "application/json")
        except Exception:
            self._send(502, b"{}", "application/json")

    def _proxy(self, m, body):
        url = UPSTREAMS[m.group(1)] + m.group(2)
        headers = {"Content-Type": "application/json", "User-Agent": UA}
        auth = self.headers.get("Authorization", "")
        if auth:
            headers["Authorization"] = auth
        req = urllib.request.Request(url, data=body, headers=headers, method=self.command)
        try:
            resp = urllib.request.urlopen(req, timeout=120)
        except urllib.error.HTTPError as e:
            return self._send(e.code, e.read(), e.headers.get("Content-Type", "application/json"))
        except Exception as e:  # network trouble
            msg = ('{"error":{"message":"relay could not reach the AI service: %s"}}' % type(e).__name__).encode()
            return self._send(502, msg, "application/json")
        self.send_response(resp.status)
        self.send_header("Content-Type", resp.headers.get("Content-Type", "application/json"))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        try:
            while True:
                chunk = resp.read1(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            resp.close()


if __name__ == "__main__":
    if not os.path.exists(PAGE):
        print("Put raccoon.html in the same folder as relay.py:", HERE)
    print("Raccoon is running at http://127.0.0.1:%d  (Ctrl+C to stop)" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
