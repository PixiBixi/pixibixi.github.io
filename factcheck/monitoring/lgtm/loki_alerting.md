---
article: docs/monitoring/lgtm/loki_alerting.md
checked: '2026-11-29'
commit: ebfd3b86b1d87238978336d9029a82abdea3fee6
sources:
- repo: loki
  path: pkg/ruler/base/ruler.go
  lines: 91,165-178
  ref: origin/main
  commit: 08d643947d05b3846586fe0675682097a2bc715e
- repo: loki
  path: pkg/ruler/config.go
  lines: 21-60
  ref: origin/main
  commit: 08d643947d05b3846586fe0675682097a2bc715e
- repo: loki
  path: pkg/ruler/rulestore/local/local.go
  lines: 22-60,145-200
  ref: origin/main
  commit: 08d643947d05b3846586fe0675682097a2bc715e
- repo: loki
  path: production/helm/loki/values.yaml
  lines: 70,387,549-556,1861-1930
  ref: origin/main
  commit: 08d643947d05b3846586fe0675682097a2bc715e
- repo: loki
  path: production/helm/loki/templates/backend/statefulset-backend.yaml
  lines: '139'
  ref: origin/main
  commit: 08d643947d05b3846586fe0675682097a2bc715e
unpinned: 3
---

# docs/monitoring/lgtm/loki_alerting.md

Article daté du 2026-02-21 (premier commit). Sources lues dans le clone local `~/Documents/work/src/loki`, après `git fetch`. Chart `loki` 7.7.0 sur main.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/monitoring/lgtm/loki_alerting.md:92 | `loki:` puis `backend:` / `extraVolumeMounts` / `extraVolumes` (volumes imbriqués sous `loki`) | `backend` est une clé de premier niveau du chart, pas un enfant de `loki`. Sous `loki:` les volumes sont ignorés, la ConfigMap n'est jamais montée. `values.yaml:1861` `backend:` puis `values.yaml:1928-1930` `extraVolumeMounts: []` / `extraVolumes: []` (sous `backend`), et `statefulset-backend.yaml:139` `{{- with (concat .Values.global.extraVolumeMounts .Values.backend.extraVolumeMounts) \| uniq }}` @ origin/main |
| ERROR | docs/monitoring/lgtm/loki_alerting.md:95 | `mountPath: "/var/loki/rules/fake"` | Le dernier segment est l'ID du tenant (`directory/<tenant>/...`, `local.go` : "cfg.Directory / userID / namespace"). `fake` n'est le tenant que si `auth_enabled: false`. Le chart a `auth_enabled: true` par défaut (`values.yaml:387`) et `pkg/loki/loki.go` : `f.BoolVar(&c.AuthEnabled, "auth.enabled", true,`. Condition non dite : avec l'auth activée, les règles dans `fake` ne sont attachées à aucun tenant réel |
| OUTDATED | docs/monitoring/lgtm/loki_alerting.md:43 | "`wal.dir` le chart Helm a un bug qui nous force à override la valeur" | Corrigé dans le chart le 2024-12-05 (commit `1a6751fc1`, "fix(helm): add default wal dir to rul..."). Le chart définit maintenant `rulerConfig.wal.dir: /var/loki/ruler-wal` (`values.yaml:549-551` @ origin/main). Le défaut Loki reste relatif : `Dir: "ruler-wal"` (`instance.go:47`). L'override reste valable sur un vieux chart, mais le bug n'existe plus, et le chemin override (`/var/loki/wal-dir`) est ici un `emptyDir` perdu à chaque restart |
| OUTDATED | docs/monitoring/lgtm/loki_alerting.md:30 | `remote_write:` avec `client:` (un seul client) | `client` est deprecated (`v3.6.23:pkg/ruler/config.go:55` : `doc:"deprecated\|description=Use 'clients' instead. Configure remote write client."`) et retiré sur main (commit `f4f2af8fc`, 2026-07-27, "chore(ruler)!: Remove deprecated remote-write 'client' setting"), seul `clients: map[string]RemoteWriteConfig` reste (`config.go:56`). Remplaçant depuis v2.7.0 (PR #6823). Pas encore dans une release v3.x lue (seuls des tags `helm-loki-*` contiennent le commit) : à préciser dans l'article |
| IMPRECISE | docs/monitoring/lgtm/loki_alerting.md:82 | "Pour appliquer les updates de rules, nous devons faire un rolling restart du statefulset loki-backend" | Pas nécessaire : le ruler relit le répertoire local à chaque poll, `f.DurationVar(&cfg.PollInterval, "ruler.poll-interval", 1*time.Minute, "How frequently to poll for rule changes.")` (`ruler.go:166`), et `local.go` relit `os.ReadDir` à chaque `ListAllRuleGroups`. Un volume ConfigMap sans `subPath` est mis à jour par le kubelet (délai de sync). Le restart n'est requis que pour une modif de `rulerConfig` |
| IMPRECISE | docs/monitoring/lgtm/loki_alerting.md:40 | "`enable_alertmanager_v2` car nous utilisons un Alertmanager récent" | Déjà `true` par défaut : `[enable_alertmanager_v2: <boolean> \| default = true]` (`ruler.go:171`, "APIv1 was deprecated in Alertmanager 0.16.0 and is removed as of 0.27.0."). Le réglage est redondant, le mettre à `false` serait le cas utile |
| IMPRECISE | docs/monitoring/lgtm/loki_alerting.md:37 | "`evaluation_interval` à 15s ... réévaluer les records toutes les 15 secondes" | Vrai pour les records, mais vaut aussi pour les alertes (même groupe). Défaut réel 1m : `f.DurationVar(&cfg.EvaluationInterval, "ruler.evaluation-interval", 1*time.Minute, "How frequently to evaluate rules.")` (`ruler.go:165`) |
| IMPRECISE | docs/monitoring/lgtm/loki_alerting.md:69 | `{{ $labels.pop }}` dans l'alerte `AnalyzePipeLastHour` | `count_over_time(...)` sans `by` ne garde que les labels de stream + `result_code`/`task` extraits par `json` ; `pop` n'existe que si c'est un label de stream de `job="monitoring_business"`. Non vérifiable sans les données : source missing |

Claims vérifiées sans écart : `evaluation_interval`, `enable_sharding` (`ruler.enable-sharding`, "Distribute rule evaluation using ring backend."), `alertmanager_url`, `storage.type: local` + `local.directory`, `remote_write.enabled`, `wal.dir` (clé existante), syntaxe LogQL `record`/`alert` des règles, StatefulSet `loki-backend` du chart (mode simple scalable), chemin de répertoire `directory/<tenant>/`.

## Tests

- Pas de snippet exécutable seul : le YAML est validé par le hook `check-code-blocks`. Pas de cluster Loki disponible, `helm template` non lancé.
- Lecture du code : `pkg/ruler/base/ruler.go`, `pkg/ruler/config.go`, `pkg/ruler/rulestore/local/local.go`, `pkg/ruler/storage/instance/instance.go`, `production/helm/loki/values.yaml`, `templates/backend/statefulset-backend.yaml`, `templates/_helpers.tpl`. `git log -S` sur `ruler-wal` (fix chart 2024-12-05) et sur `yaml:"client,omitempty"` (retrait 2026-07-27).
- Freshness : tags Loki récents v3.7.11, v4.0.0-rc.6 ; chart 7.7.0 (appVersion 3.6.20).

Tally: claims=14 ERROR=2 OUTDATED=2 IMPRECISE=4
