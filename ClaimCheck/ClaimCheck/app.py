"""Local, synthetic claims review demo. Run with python3 app.py."""
import json
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent


def load_claims(plan="all"):
    """Keep demo data in memory and bind the selected plan as a query parameter."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript((ROOT / "sample.sql").read_text(encoding="utf-8"))
        db.execute("PRAGMA query_only = ON")
        rows = db.execute("""
            SELECT c.id, p.name AS plan, c.billed, c.patient, c.insurer
            FROM claims AS c JOIN plans AS p ON p.id = c.plan
            WHERE ? = 'all' OR p.id = ?
            ORDER BY c.id
        """, (plan, plan))
        return [dict(row) for row in rows]
def review(claim):
    """A positive difference triggers review. A tie passes."""
    difference = claim["patient"] - claim["insurer"]
    return {**claim, "difference": difference,
            "flag": "Patient paid more" if difference > 0 else None}


def report(plan="all"):
    claims = [review(row) for row in load_claims(plan)]
    return {
        "rule": "Flag a claim when the patient paid more than the plan. Equal payments pass.",
        "unit": "USD cents",
        "claims": claims,
        "flagged": sum(c["flag"] is not None for c in claims),
        "billed": sum(c["billed"] for c in claims),
        "patient_paid": sum(c["patient"] for c in claims),
    }




class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, mime="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            return self.reply(200, (ROOT / "index.html").read_bytes(), "text/html")
        if url.path != "/api/claims":
            return self.reply(404, {"error": "Unknown route"})
        query = parse_qs(url.query, keep_blank_values=True)
        plans = query.get("plan", ["all"])
        if set(query) - {"plan"} or len(plans) != 1 or plans[0] not in ("A", "B", "all"):
            return self.reply(400, {"error": "Choose one plan: A, B or all"})
        self.reply(200, report(plans[0]))


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("Open http://127.0.0.1:8765 in your browser. Ctrl+C stops the demo.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
