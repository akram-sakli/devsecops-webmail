import json
P = {"type": "prometheus", "uid": "${ds}"}
L = {"type": "loki", "uid": "${dsl}"}
n = [0]

def panel(title, typ, x, y, w, h, targets, ds, unit="none", extra=None, opts=None):
    n[0] += 1
    p = {
        "id": n[0], "title": title, "type": typ, "datasource": ds,
        "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "targets": [{"refId": chr(65 + i), "expr": e, "legendFormat": l, "datasource": ds}
                    for i, (e, l) in enumerate(targets)],
        "fieldConfig": {"defaults": {"unit": unit}, "overrides": []},
    }
    if extra:
        p["fieldConfig"]["defaults"].update(extra)
    if opts:
        p["options"] = opts
    return p

def thr(color):
    return {"thresholds": {"mode": "absolute", "steps": [
        {"color": "green", "value": None}, {"color": color, "value": 1}]}}

blue = {"thresholds": {"mode": "absolute", "steps": [{"color": "blue", "value": None}]}}
ERR = '|~ "(?i)error|warn|fail|denied|unauthorized"'

panels = [
    panel("ZAP - High", "stat", 0, 0, 4, 5, [('zap_alerts{risk="high"}', "")], P, "none", thr("red")),
    panel("ZAP - Medium", "stat", 4, 0, 4, 5, [('zap_alerts{risk="medium"}', "")], P, "none", thr("orange")),
    panel("ZAP - Low", "stat", 8, 0, 4, 5, [('zap_alerts{risk="low"}', "")], P, "none", thr("yellow")),
    panel("ZAP - Info", "stat", 12, 0, 4, 5, [('zap_alerts{risk="info"}', "")], P, "none", blue),
    panel("Age du dernier scan ZAP", "stat", 16, 0, 8, 5,
          [('time() - security_report_timestamp_seconds{tool="zap"}', "")], P, "s"),
    panel("Alertes ZAP par niveau", "bargauge", 0, 5, 8, 8,
          [("zap_alerts", "{{risk}}")], P, "none", None,
          {"orientation": "horizontal", "displayMode": "gradient"}),
    panel("Logs webmail : erreurs et volume (par minute)", "timeseries", 8, 5, 16, 8,
          [(f'sum(count_over_time({{container="webmail-app"}} {ERR} [1m]))', "erreurs/warn"),
           ('sum(count_over_time({container="webmail-app"}[1m]))', "total lignes")], L),
    panel("Logs webmail (temps reel)", "logs", 0, 13, 24, 10,
          [('{container="webmail-app"}', "")], L, "none", None,
          {"showTime": True, "wrapLogMessage": True, "sortOrder": "Descending"}),
]
dash = {
    "title": "Securite - Webmail", "uid": "webmail-security",
    "schemaVersion": 39, "version": 1, "refresh": "30s",
    "time": {"from": "now-1h", "to": "now"},
    "templating": {"list": [
        {"name": "ds", "label": "Prometheus", "type": "datasource", "query": "prometheus", "current": {}},
        {"name": "dsl", "label": "Loki", "type": "datasource", "query": "loki", "current": {}}]},
    "panels": panels,
}
with open("grafana/dashboards/webmail-security.json", "w") as f:
    json.dump(dash, f, indent=2)
print("ok")
