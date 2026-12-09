# Plateforme DevSecOps + Observabilité : Webmail (SnappyMail)

## 1. Architecture

```mermaid
flowchart LR
  DEV["Développeur"] -->|"commit / Pull Request"| GH["GitHub (protect-main)"]
  GH --> CI

  subgraph CI["GitHub Actions : SSDLC"]
    G["Gitleaks : secrets"] --> IS
    S["Semgrep : SAST"] --> IS
    T["Trivy fs : SCA"] --> IS
    IS["Trivy image"] --> Z["OWASP ZAP : DAST"]
  end

  subgraph VM["VM Ubuntu : réseau platform-net"]
    APP["SnappyMail (webmail-app)"]
    BB["blackbox-exporter"] -->|"sonde HTTP"| APP
    CA["cAdvisor"] -->|"CPU / RAM / réseau"| APP
    NE["Node Exporter + textfile ZAP"]
    PT["Promtail"] -->|"logs conteneur"| LK["Loki"]
    PR["Prometheus"] --> BB
    PR --> CA
    PR --> NE
    GR["Grafana : dashboards + alerting"] --> PR
    GR --> LK
    GR -->|"webhook"| AR["alert-receiver"]
    K6["k6 : charge"] -->|"HTTP"| APP
  end

  Z -.->|"rapports ZAP (repo)"| NE
```

Les deux blocs forment une seule chaîne : la CI bloque les vulnérabilités avant déploiement, la supervision surveille l'application en exécution, et les résultats du DAST alimentent le dashboard Sécurité.

## 2. Chaîne CI/CD (SSDLC)

| Contrôle | Outil | Politique |
|---|---|---|
| Secrets | Gitleaks | Bloque sur toute détection |
| SAST | Semgrep (p/ci + règle custom `security/semgrep-rules.yml`) | Bloque sur sévérité ERROR |
| SCA | Trivy fs | Bloque sur CRITICAL, rapport HIGH non bloquant |
| Image | Trivy image | Bloque sur CRITICAL, dépend des 3 jobs précédents |
| DAST | OWASP ZAP baseline | Règles `security/zap-rules.conf` : FAIL bloque (XSS, injections), WARN non bloquant |

- Déclenchement : push, Pull Request vers `main`.
- Branche `main` protégée (ruleset `protect-main`) : Semgrep, Trivy fs et Gitleaks sont obligatoires, donc pas de push direct.
- Tout passe par branche + PR. Le rapport ZAP est publié en artifact (`zap-reports`).
- Choix : CLI Docker pour Trivy et Gitleaks (les actions officielles posaient problème).

## 3. Observabilité

| Besoin | Composant |
|---|---|
| Métriques conteneur (CPU, RAM, réseau) | cAdvisor + Prometheus |
| Métriques hôte | Node Exporter |
| Disponibilité et temps de réponse | blackbox-exporter (sonde HTTP) |
| Logs | Promtail + Loki |
| Résultats sécurité (ZAP) | textfile collector (`monitoring/scripts/security_metrics.py`) |
| Dashboards | Grafana provisionné : Disponibilité et Performances, Sécurité |
| Alerting | Grafana : « Webmail DOWN », « CPU webmail > 80% », webhook local |

Tout est versionné dans `monitoring/` (dashboards générés par `gen_perf.py` et `gen_sec.py`, provisioning Grafana, override Docker Compose).

## 4. Validation (résultats)

- Charge k6 (25 utilisateurs virtuels, 1 min) : 749 requêtes, 0 % d'échec, p95 = 33 ms, max 1,53 s; seuils validés (p95 < 1500 ms, échecs < 5 %).
- DAST ZAP baseline : FAIL 0, WARN 12, PASS 56.
- SAST : vulnérabilité introduite (mot de passe en dur, branche `demo-vuln`, PR #1) : Semgrep rouge, Image Scan non exécuté.
- Alertes : arrêt de `webmail-app` donne `ALERT FIRING` puis `ALERT RESOLVED`; saturation CPU donne `ALERT FIRING | CPU webmail > 80%`.

## 5. Choix et limites

- **Traces (Tempo + OpenTelemetry) non déployées** : la VM n'a que 3,8 Go de RAM, déjà utilisés par Prometheus, Loki, Grafana et les scans ZAP. Le webmail est une image tierce (SnappyMail, PHP) sans instrumentation OpenTelemetry native. Le besoin est couvert par les métriques (cAdvisor), les logs (Loki) et la sonde de latence (blackbox). Évolution possible : Tempo avec un collecteur OTel sur une VM plus grande.
- **Trivy côté CI uniquement** : depuis la VM, le téléchargement de la base de vulnérabilités est coupé (connexion réinitialisée par le miroir). Les résultats Trivy sont donc produits par la CI, ZAP alimente le dashboard Sécurité.
- **ZAP baseline** : scan passif, un scan actif serait plus complet mais plus lourd.
- **Notifications** : webhook local pour la démonstration; mail ou Slack sont possibles via les contact points Grafana.
