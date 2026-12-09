import json, os
base = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(base, "..", ".."))
out = os.path.abspath(os.path.join(base, "..", "textfile", "security.prom"))
RISK = {"0": "info", "1": "low", "2": "medium", "3": "high"}
counts = {v: 0 for v in RISK.values()}
zp = os.path.join(root, "security", "reports", "zap-report.json")
with open(zp) as f:
    z = json.load(f)
for site in z.get("site", []):
    for a in site.get("alerts", []):
        counts[RISK.get(str(a.get("riskcode")), "info")] += 1
lines = ["# TYPE zap_alerts gauge"]
for k, v in counts.items():
    lines.append('zap_alerts{risk="%s"} %d' % (k, v))
lines.append('security_report_timestamp_seconds{tool="zap"} %d' % os.path.getmtime(zp))
tmp = out + ".tmp"
with open(tmp, "w") as f:
    f.write("\n".join(lines) + "\n")
os.chmod(tmp, 0o644)
os.rename(tmp, out)
print("ok:", out)
