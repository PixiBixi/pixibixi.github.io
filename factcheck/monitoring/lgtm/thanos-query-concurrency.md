---
article: docs/monitoring/lgtm/thanos-query-concurrency.md
checked: '2026-11-29'
commit: 39aadbeca4bff6b0bf7708c8462728877591f227
sources: []
unpinned: 11
---

# docs/monitoring/lgtm/thanos-query-concurrency.md

Article daté du 2026-08-31 (premier commit). Les noms de flags, valeurs par défaut, noms de métriques et comportements de gate vérifiés dans le source concordent. Les chiffres de prod (mesures, valeurs de la flotte) ne sont pas vérifiables depuis le source : listés comme "source missing".

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:33 | "les requêtes instantanées, qui ne se découpent jamais" | Pas de split par intervalle, mais `--query-frontend.vertical-shards` (défaut non posé, donc 0) active un `PromQLShardingMiddleware` sur les requêtes instantanées : `if numShards > 0 { ... PromQLShardingMiddleware(analyzer, numShards, limits, codec, reg) }` (`pkg/queryfrontend/roundtrip.go:355-362 @ origin/main`). Vrai tant que le flag n'est pas posé. Le "ne cache pas" est correct : aucun middleware de cache dans `newInstantQueryTripperware` (`roundtrip.go:343-383`). |
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:48 | "`queryGate.Start()` est le premier appel de `Series()`" | `Series()` construit d'abord `srv := newFlushableServer(newBatchableServer(...))`, puis `if s.queryGate != nil { ... s.queryGate.Start(srv.Context())` (`pkg/store/bucket.go:1559-1569 @ origin/main`). Le gate est bien avant tout travail réel, donc l'attente est incluse dans `grpc_server_handling_seconds` : conclusion juste, formulation littérale non. |
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:142 | "le p99 est collé au cap, soit une centaine de minutes par semaine" | Incohérent avec la ligne 92 (gate au plafond 0,44 % des minutes, soit 44 min/semaine). 1 % des 10080 min fait ~100 min, mais seulement 44 min sont au plafond : le p99 ne peut être "collé au cap" que s'il est proche, pas égal. Reformuler (p99 proche du cap, 44 min au plafond). Mesure, source missing. |
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:140 | "fait échouer la requête par `--query.timeout` ou `--store.response-timeout`" | `promgate.Start` rend bien `ctx.Err()` : `case <-ctx.Done(): return ctx.Err()` (`prometheus util/gate/gate.go:28-35 @ origin/main`). `--query.timeout` défaut `2m` (`cmd/thanos/query.go:100-101`). Mais `--store.response-timeout` vaut `Default("0ms")` (désactivé, `query.go:174`) et son aide dit "a Store will be ignored and partial data will be returned if it's enabled" : par défaut il ne fait rien, et avec la réponse partielle il ignore le store au lieu de faire échouer la requête. |
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:62 | "`postings` et `chunks`, d'un ordre de grandeur au-dessus" | Les valeurs `postings`, `series`, `chunks` existent bien (`bucket.go:1736-1744`), buckets `ExponentialBuckets(200, 2, 15)` donc 200 est le premier bord (`bucket.go:222-226`). L'ordre de grandeur est une mesure : source missing. |
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:31 | "sur 2 pods par stack et pas un de plus" ; l.76 valeurs de prod (128 / 64 / 50) | Description de la config propre de l'auteur, non vérifiable depuis le source (pas de repo de config consulté) : source missing. |
| IMPRECISE | docs/monitoring/lgtm/thanos-query-concurrency.md:33,55,82,88,92-94,97,99,135,142 | Mesures de flotte (2,5 / 84 ; x4,5 / x190, 0,7 ms à 132 ms ; 74 vers 21 ; 192 ; 171/s ; 0,44 % ; 102 ms / 1,6 s / 26 s ; 1,5 sélecteur ; 468 ; 98 %) | Non vérifiables dans le source : source missing. Cohérence arithmétique vérifiée : 132/0,7 = ~189 (x190 ok) ; 14x4 = 56 pour 20 (2,8x, "presque 3 fois" ok) ; 3x64 = 192 et 4x50 = 200 > 192 ; 14x1,5 = 21 ; 14x3 = 42 < 50 et 14x4 = 56 > 50 ; 0,44 % x 10080 = 44 min ; 5/30 = un sixième ; 2 000 000 / 200 000 = 10. |

## Claims vérifiés et confirmés (sans écart)

- `--query-range.max-query-parallelism` défaut 14 : `cmd/thanos/query_frontend.go:108-109` : `Default("14")`.
- `--labels.max-query-parallelism` défaut 14, endpoints labels : `query_frontend.go:126-127`.
- `--query.max-concurrent-select` défaut 4, "per a query" : `cmd/thanos/query.go:118-119` : `"Maximum number of select requests made concurrently per a query."`. Gate par requête via `gateProviderFn: func() gate.Gate { return gf.New() }` (`pkg/query/querier.go:108-109`), gate d'un select acquise dans une goroutine par `Select` (`querier.go:318-330`). Donc `min(nb sélecteurs, 4)` correct.
- `--query.max-concurrent` défaut 20 : `query.go:112-113`.
- `--store.grpc.series-max-concurrency` défaut 20 : `cmd/thanos/store.go:146` : `"Maximum number of concurrent Series calls."`.
- `--store.limits.request-series` et `--store.limits.request-samples` défaut 0, "0 means no limit" : `pkg/store/limiter.go:114-115`.
- `--store.grpc.downloaded-bytes-limit` défaut 0 : `store.go:142-144`.
- `queryGate` utilisé uniquement dans `Series()` (`bucket.go:1567-1575`), aucune occurrence dans `LabelNames` (1864) ni `LabelValues` (2080) : confirmé par `git grep queryGate`.
- Gate store nommée `thanos_bucket_store_series_` + `gate_queries_*` (`store.go:416`, `gate.go:107-128`) : `thanos_bucket_store_series_gate_queries_total`, `_max`, `_duration_seconds` ; Help exact : `"How many seconds it took for %s to wait at the gate."` (`gate.go:128`) : citation de l'article correcte.
- Gate PromQL `thanos_query_concurrent_gate_queries_in_flight` / `_max` : préfixe `thanos_query_concurrent_` (`query.go:601-605`) + `gate_%s_in_flight`. Gate selects `thanos_query_concurrent_selects_gate_selects_in_flight` : préfixe `concurrent_selects_` (`querier.go:86`) sous `thanos_query_` (`query.go:498`). Nom cité l.97 correct.
- `thanos_bucket_store_queries_dropped_total`, label `reason` = `series`, `chunks`, `bytes` (`bucket.go:281-284, 1588-1598`), uniquement alimenté par les limiters (`limiter.go:61-80`) : correct.
- `grpc_server_handling_seconds` avec `grpc_method="Series"` : histogramme activé côté serveur (`pkg/server/grpc/grpc.go:63`).
- `[5m:]` reprend l'intervalle d'évaluation par défaut : `--query.default-evaluation-interval` défaut `1m` (`query.go:169`) ; 1 min aussi par défaut côté Prometheus.
- Fan-out aux stores filtré par timerange et matchers : `storeMatches(ctx, ..., st, minTime, maxTime, matchers...)` (`pkg/store/proxy.go:646, 672`).

## Fraîcheur

Article du 2026-08-31, source lu à `origin/main` (v0.42.4-269, tag le plus récent v0.42.5). `git log --since=2026-01-01` sur `pkg/gate`, `store.go`, `limiter.go`, `roundtrip.go` : rien qui touche un claim (`573319fe fix(query): enforce store limits for batched series` concerne l'application des limites, pas leurs défauts ; `53f4b33a query-frontend: add retries` sans effet). Pas de mots périmés ("preview", "bientôt") dans l'article.

## Tests

- Lecture du source à `origin/main` (commit a260a9bb741ef9c01e25be085fc6813cce99f3a4) après `git fetch` : flags, défauts, noms de métriques, câblage des gates, middlewares du frontend : tous confirmés comme ci-dessus.
- Lecture de `util/gate/gate.go` dans le clone prometheus pour le retour de `ctx.Err()`.
- Snippets PromQL non exécutés (pas de Prometheus/Thanos disponible avec ces métriques) : syntaxe relue à la main, `max_over_time((... / on (pod) ...)[$__interval:1m])` valide ; `$__interval` est une variable Grafana, valide dans ce contexte. Les blocs yaml/json ne sont pas concernés (hook existant).

Tally: claims=48 ERROR=0 OUTDATED=0 IMPRECISE=7
