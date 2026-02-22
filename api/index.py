from http.server import BaseHTTPRequestHandler
import json

DATA = [
  {"region":"apac","service":"checkout","latency_ms":107.52,"uptime_pct":97.739,"timestamp":20250301},
  {"region":"apac","service":"recommendations","latency_ms":221.06,"uptime_pct":98.245,"timestamp":20250302},
  {"region":"apac","service":"recommendations","latency_ms":215.43,"uptime_pct":97.264,"timestamp":20250303},
  {"region":"apac","service":"analytics","latency_ms":195.19,"uptime_pct":99.451,"timestamp":20250304},
  {"region":"apac","service":"checkout","latency_ms":168.9,"uptime_pct":97.556,"timestamp":20250305},
  {"region":"apac","service":"checkout","latency_ms":147.86,"uptime_pct":97.47,"timestamp":20250306},
  {"region":"apac","service":"analytics","latency_ms":195.33,"uptime_pct":98.251,"timestamp":20250307},
  {"region":"apac","service":"analytics","latency_ms":237.48,"uptime_pct":99.347,"timestamp":20250308},
  {"region":"apac","service":"catalog","latency_ms":142.67,"uptime_pct":97.437,"timestamp":20250309},
  {"region":"apac","service":"checkout","latency_ms":109.1,"uptime_pct":98.953,"timestamp":20250310},
  {"region":"apac","service":"checkout","latency_ms":215.1,"uptime_pct":97.515,"timestamp":20250311},
  {"region":"apac","service":"payments","latency_ms":204.48,"uptime_pct":99.172,"timestamp":20250312},
  {"region":"emea","service":"support","latency_ms":140.36,"uptime_pct":97.698,"timestamp":20250301},
  {"region":"emea","service":"recommendations","latency_ms":133.66,"uptime_pct":97.763,"timestamp":20250302},
  {"region":"emea","service":"catalog","latency_ms":213.95,"uptime_pct":97.952,"timestamp":20250303},
  {"region":"emea","service":"catalog","latency_ms":170.9,"uptime_pct":98.222,"timestamp":20250304},
  {"region":"emea","service":"analytics","latency_ms":217.53,"uptime_pct":97.745,"timestamp":20250305},
  {"region":"emea","service":"catalog","latency_ms":100.35,"uptime_pct":98.701,"timestamp":20250306},
  {"region":"emea","service":"recommendations","latency_ms":206.22,"uptime_pct":97.23,"timestamp":20250307},
  {"region":"emea","service":"analytics","latency_ms":209.18,"uptime_pct":98.436,"timestamp":20250308},
  {"region":"emea","service":"catalog","latency_ms":161.04,"uptime_pct":99.019,"timestamp":20250309},
  {"region":"emea","service":"support","latency_ms":232.94,"uptime_pct":99.123,"timestamp":20250310},
  {"region":"emea","service":"support","latency_ms":156.5,"uptime_pct":97.411,"timestamp":20250311},
  {"region":"emea","service":"payments","latency_ms":216.96,"uptime_pct":97.466,"timestamp":20250312},
  {"region":"amer","service":"analytics","latency_ms":153.1,"uptime_pct":98.536,"timestamp":20250301},
  {"region":"amer","service":"recommendations","latency_ms":143.94,"uptime_pct":99.476,"timestamp":20250302},
  {"region":"amer","service":"payments","latency_ms":143.06,"uptime_pct":97.174,"timestamp":20250303},
  {"region":"amer","service":"support","latency_ms":139.19,"uptime_pct":99.237,"timestamp":20250304},
  {"region":"amer","service":"payments","latency_ms":137.46,"uptime_pct":99.34,"timestamp":20250305},
  {"region":"amer","service":"checkout","latency_ms":208.26,"uptime_pct":97.579,"timestamp":20250306},
  {"region":"amer","service":"catalog","latency_ms":119.88,"uptime_pct":97.312,"timestamp":20250307},
  {"region":"amer","service":"analytics","latency_ms":194.97,"uptime_pct":97.669,"timestamp":20250308},
  {"region":"amer","service":"support","latency_ms":191.47,"uptime_pct":97.886,"timestamp":20250309},
  {"region":"amer","service":"recommendations","latency_ms":185.97,"uptime_pct":99.075,"timestamp":20250310},
  {"region":"amer","service":"payments","latency_ms":201.2,"uptime_pct":97.366,"timestamp":20250311},
  {"region":"amer","service":"catalog","latency_ms":127.74,"uptime_pct":98.881,"timestamp":20250312},
]

def compute_metrics(records, threshold_ms):
    latencies = sorted(r["latency_ms"] for r in records)
    n = len(latencies)
    avg_latency = round(sum(latencies) / n, 4)
    idx = min(int(0.95 * n), n - 1)
    p95_latency = round(latencies[idx], 4)
    avg_uptime = round(sum(r["uptime_pct"] for r in records) / n, 4)
    breaches = sum(1 for r in records if r["latency_ms"] > threshold_ms)
    return {
        "avg_latency": avg_latency,
        "p95_latency": p95_latency,
        "avg_uptime": avg_uptime,
        "breaches": breaches,
    }

class handler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        regions = body.get("regions", [])
        threshold_ms = body.get("threshold_ms", 200)

        result = {}
        for region in regions:
            records = [r for r in DATA if r["region"] == region]
            if records:
                result[region] = compute_metrics(records, threshold_ms)

        response = json.dumps(result).encode()
        self.send_response(200)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        pass
