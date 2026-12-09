import json
DS = {"type": "prometheus", "uid": "${ds}"}
n = [0]

def panel(title, typ, x, y, w, h, targets, unit, extra=None):
    n[0] += 1
    p = {
        "id": n[0], "title": title, "type": typ, "datasource": DS,
        "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "targets": [{"refId": chr(65 + i), "expr": e, "legendFormat": l, "datasource": DS}
                    for i, (e, l) in enumerate(targets)],
        "fieldConfig": {"defaults": {"unit": unit}, "overrides": []},
    }
    if extra:
        p["fieldConfig"]["defaults"].update(extra)
    return p

updown = {
    "mappings": [{"type": "value", "options": {
        "0": {"text": "DOWN", "color": "red"},
        "1": {"text": "UP", "color": "green"}}}],
    "thresholds": {"mode": "absolute", "steps": [
        {"color": "red", "value": None}, {"color": "green", "value": 1}]},
}
cpu_thr = {"thresholds": {"mode": "absolute", "steps": [
    {"color": "green", "value": None}, {"color": "orange", "value": 60},
    {"color": "red", "value": 80}]}}

C = 'name="webmail-app"'
panels = [
    panel("Etat de l'application", "stat", 0, 0, 4, 5,
          [("probe_success{job=\"blackbox-webmail\"}", "")], "none", updown),
    panel("Disponibilite (1h)", "stat", 4, 0, 4, 5,
          [("avg_over_time(probe_success{job=\"blackbox-webmail\"}[1h])*100", "")],
          "percent", {"min": 0, "max": 100, "thresholds": {"mode": "absolute", "steps": [{"color": "red", "value": None}, {"color": "green", "value": 99}]}}),
    panel("Temps de reponse HTTP", "stat", 8, 0, 4, 5,
          [("probe_duration_seconds{job=\"blackbox-webmail\"}", "")], "s"),
    panel("CPU webmail (%)", "stat", 12, 0, 6, 5,
          [(f"sum(rate(container_cpu_usage_seconds_total{{{C}}}[1m]))*100", "")],
          "percent", cpu_thr),
    panel("RAM webmail", "stat", 18, 0, 6, 5,
          [(f"container_memory_usage_bytes{{{C}}}", "")], "bytes", {"thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": None}]}}),
    panel("Temps de reponse HTTP (courbe)", "timeseries", 0, 5, 12, 8,
          [("probe_duration_seconds{job=\"blackbox-webmail\"}", "reponse")], "s"),
    panel("Disponibilite (courbe)", "timeseries", 12, 5, 12, 8,
          [("probe_success{job=\"blackbox-webmail\"}", "up")], "none",
          {"min": 0, "max": 1}),
    panel("CPU webmail (%)", "timeseries", 0, 13, 12, 8,
          [(f"sum(rate(container_cpu_usage_seconds_total{{{C}}}[1m]))*100", "cpu")],
          "percent", cpu_thr),
    panel("RAM webmail", "timeseries", 12, 13, 12, 8,
          [(f"container_memory_usage_bytes{{{C}}}", "ram")], "bytes"),
    panel("Reseau webmail", "timeseries", 0, 21, 12, 8,
          [(f"sum(rate(container_network_receive_bytes_total{{{C}}}[1m]))", "rx"),
           (f"sum(rate(container_network_transmit_bytes_total{{{C}}}[1m]))", "tx")], "Bps"),
    panel("CPU hote (%)", "timeseries", 12, 21, 12, 8,
          [('100-(avg(rate(node_cpu_seconds_total{mode="idle"}[1m]))*100)', "hote")],
          "percent", cpu_thr),
]
dash = {
    "title": "Disponibilite et Performances - Webmail",
    "uid": "webmail-perf", "schemaVersion": 39, "version": 1,
    "refresh": "10s", "time": {"from": "now-30m", "to": "now"},
    "templating": {"list": [{"name": "ds", "label": "Prometheus",
                             "type": "datasource", "query": "prometheus", "current": {}}]},
    "panels": panels,
}
with open("grafana/dashboards/webmail-perf.json", "w") as f:
    json.dump(dash, f, indent=2)
print("ok")
