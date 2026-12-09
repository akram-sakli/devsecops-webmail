from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            d = json.loads(body)
            for a in d.get("alerts", []):
                print("ALERT %s | %s | %s" % (
                    a.get("status", "?").upper(),
                    a.get("labels", {}).get("alertname", "?"),
                    a.get("annotations", {}).get("summary", "")), flush=True)
        except Exception:
            print("RAW", body[:300], flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass

HTTPServer(("0.0.0.0", 5001), H).serve_forever()
