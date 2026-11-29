---
article: docs/monitoring/lgtm/grafana-cloud-migration.md
checked: '2026-11-29'
commit: 5343304dfc6211846d76fd070026d18195ae80a4
sources:
- repo: grafana
  path: pkg/services/ngalert/eval/eval.go
  lines: '730'
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/api/api_provisioning.go
  lines: 134-575
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/provisioning/validation/provenance.go
  lines: 20-70
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/provisioning/alert_rules.go
  lines: 190-232, 800-830
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/state/state.go
  lines: 467-526
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/state/manager.go
  lines: 651-690
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/api/prometheus/api_prometheus.go
  lines: 395-430
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: pkg/services/ngalert/accesscontrol/testdata/basic_role_grants.snapshot.json
  lines: whole file
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana
  path: apps/dashboard/pkg/migration/conversion/v1_to_v2alpha1.go
  lines: 500, 567-640, 893-899
  ref: origin/main
  commit: e09ef249c60d25e6f2786122ec5cd606f9c9c44b
- repo: grafana-cloud-monitoring-datasource
  path: pkg/cloudmonitoring/cloudmonitoring.go
  lines: 667-683
  ref: HEAD
  commit: 50e7caef4b20d43efb0f30f2152603d1533d9f0f
- repo: gcx
  path: internal/providers/dashboards/crud.go
  lines: 138-157
  ref: origin/main
  commit: 52c3f57eca10a47ca6874889c546ecd68cd9021d
unpinned: 7
---

# docs/monitoring/lgtm/grafana-cloud-migration.md

Article daté du 2026-09-23 (premier commit), dernière retouche 2026-10-05. Grafana courant : v13.3.x. Aucune erreur bloquante trouvée : les comportements d'alerting, de provisioning, de datasource et les deux snippets `jq` tiennent. 4 écarts de précision, 1 point non sourçable.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/monitoring/lgtm/grafana-cloud-migration.md:195 | "`/api/v1/rules/history?ruleUID=<uid>`, qui renvoie un data frame dont les champs sont `time`, `text`, `prev`, `next` et `data`. Il n'y a pas de champ `current`" | Vrai seulement pour le backend d'historique `annotation`. Avec le backend Loki (celui à vérifier côté Cloud), le frame a les champs `time`, `line`, `labels`, et `current` existe dans le JSON de `line`. Un script écrit pour la forme annotation ne marche pas tel quel. `pkg/services/ngalert/state/historian/annotation.go:208-212 @ origin/main` : `data.NewField("time", lbls, times)`, `data.NewField("text", lbls, texts)`, `data.NewField("prev", lbls, prevStates)`, `data.NewField("next", lbls, nextStates)`, `data.NewField("data", lbls, values)`. `loki.go:40-42` : `dfTime   = "time"`, `dfLine   = "line"`, `dfLabels = "labels"` ; `loki.go:388` : `Current       string`json:"current"``. |
| IMPRECISE | docs/monitoring/lgtm/grafana-cloud-migration.md:187 | "L'état courant de chaque rule vient de l'API ruler." (suivi de `/api/prometheus/grafana/api/v1/rules`) | L'URL est l'API compatible Prometheus, pas l'API ruler (`/api/ruler/grafana/api/v1/rules`). Le comportement décrit est juste : `pkg/services/ngalert/api/prometheus/api_prometheus.go:426 @ origin/main` : `return "inactive"` dans le `default:` de `RuleStateToAPIString`, donc Normal, NoData et Error sortent `inactive`. Route : `generated_base_api_prometheus.go:72` : `toMacaronPath("/api/prometheus/grafana/api/v1/rules")`. |
| IMPRECISE | docs/monitoring/lgtm/grafana-cloud-migration.md:50 | "`grafana` ou son ancien nom `-- Grafana --`" | `-- Grafana --` n'est pas un ancien nom : c'est le `name` actuel du plugin built-in, toujours utilisé (`id` = `grafana`). `public/app/plugins/datasource/grafana/plugin.json:3-4 @ origin/main` : `"name": "-- Grafana --",` `"id": "grafana",`. Et `transformSceneToSaveModelSchemaV2.ts:770` émet encore `{ type: 'grafana', uid: '-- Grafana --' }`. Les 2 formes sont à traiter comme valides, aucune n'est obsolète. |
| IMPRECISE | docs/monitoring/lgtm/grafana-cloud-migration.md:93 | "La conversion obtient ce `y` en retranchant la position de la row à celui stocké dans `panels[].panels[]`" | La conversion retranche aussi la hauteur de la row : `apps/dashboard/pkg/migration/conversion/v1_to_v2alpha1.go:893-897 @ origin/main` : `return panelY - rowY - GRID_ROW_HEIGHT` avec `const GRID_ROW_HEIGHT = 1` (l. 500). Le mécanisme du `y` négatif reste correct, et la correction par décalage au min fonctionne. |
| IMPRECISE | docs/monitoring/lgtm/grafana-cloud-migration.md:40 | "Un dashboard stocké en schéma v2 est servi converti en v1 par `/api/dashboards`: le sauver par là risque de le repasser en v1" | Source missing : aucune conversion v2 vers v1 trouvée dans `pkg/api/dashboard.go` ni `pkg/services/dashboards`. Seul garde-fou lu : `pkg/services/dashboards/models.go:407` : `const LooksLikeV2SpecMessage = "dashboard appears to be in v2 format. Please use the /apis/dashboard.grafana.app/v2 API"` (rejet 400 d'un corps v2 sur l'API legacy). Non validé. |

## Claims vérifiées sans écart

- `X-Disable-Provenance` : présence du header suffit, provenance `none` sinon `api` (`api_provisioning.go:564-568`). Une provenance `api` ou Terraform se réinitialise, file/repo non (`validation/provenance.go:20-70`, `alert_rules.go:800-830` : `if !validation.CanUpdateManagerInRuleGroup(storedManager, manager)`), donc le `DELETE` d'une rule provisionnée par fichier échoue même avec le header.
- `PUT /v1/provisioning/folder/{FolderUID}/rule-groups/{Group}` remplace le groupe (`ReplaceRuleGroup`), `PUT /v1/provisioning/policies` remplace l'arbre. Création d'une rule seule : `var interval = service.defaultIntervalSeconds` si le groupe n'existe pas (`alert_rules.go:201`).
- `looks like time series data, only reduced data can be alerted on.` : `eval.go:730`, erreur d'évaluation, donc `health: error` (`manager.go:671-678`). Avec `exec_err_state` OK, `resultNormal` est appelé et `Error` remis à nil : la rule reste `ok` (`state.go:518-520`). Confirme l'explication de la rule verte.
- `[REDACTED]` : `provisioning_contactpoints.go:149`. Export `?decrypt=true` : `api_provisioning.go:176`. Seul le rôle Admin porte `alert.provisioning.secrets:read` (snapshot `basic_role_grants`, Editor et Viewer : 0).
- `notification_settings.receiver` : champ `json:"notification_settings"` présent sur la rule provisionnée.
- Datasources built-in : `-- Mixed --`, `-- Dashboard --`, `__expr__`, `-100` (`pkg/expr/service.go:27-41`, `OldDatasourceUID = "-100"`). Chaîne nue avant 8.3 : migration schema v33 (`schemaversion/v33.go`).
- 412 sur `version` périmée : `errors.go:20-23` (`StatusCode: 412`, `Status: "version-mismatch"`). `version` absent de `/api/search` : struct `Hit` sans champ `version`. `updated` présent dans la rule provisionnée (`provisioning_alert_rules.go:172`).
- Cloud Monitoring : `ensureProject` renvoie `projectName` s'il est non vide, sinon `defaultProject` (`cloudmonitoring.go:667-672`).
- `allow_loading_unsigned_plugins` : `conf/defaults.ini:2331`. `keep_firing_for` existe (`alert_rule.go:377`).
- Freshness (releases depuis 2026-09-23) : aucun changement sur `eval.go`, la conversion v1 vers v2 des rows ni les permissions de rôles qui touche une claim.

## Non sourçable

- Lignes 85-87 : catalogue de plugins Grafana Cloud et installation du plugin Altinity ClickHouse sur Cloud : documentation produit, pas de code upstream. Non validé.
- Chiffres de la migration (1000 dashboards, 250 rules, 78/383/162/38/91/45/18/27/50 etc.) : mesures de l'auteur, hors source publique.
- Ligne 147 : "Un compte Editor prend un 403 qui nomme la permission manquante" : le message existe côté middleware (`accesscontrol/middleware.go:141` : `"You'll need additional permissions to perform this action. Permissions needed: %s"`), pas tracé sur le chemin exact de l'export. Non rejoué.

## Tests

- `jq` 1.8.2 sur un JSON v2 synthétique (RowsLayout avec 2 `GridLayoutItem` à `y` -152 et -148, plus un dashboard sain) : le snippet de repérage (l. 98-99) sort uniquement le dashboard fautif ; le snippet de correction (l. 105-107) donne `[0,4]`, positions relatives conservées. OK.
- `gcx dashboards list` : `--limit 0` = tous les résultats (`crud.go:145`, "0 fetches all pages"), `-o json` accepté. Non exécuté contre un Grafana réel.
- Blocs `json` : non revérifiés (couverts par `check-code-blocks`).
- Clone `grafana/grafana` (blobless) `git fetch` puis `git show origin/main:<path>`, clone créé de `grafana/grafana-cloud-monitoring-datasource` dans `~/Documents/work/src`.

Tally: claims=44 ERROR=0 OUTDATED=0 IMPRECISE=5
