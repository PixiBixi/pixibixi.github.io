---
article: docs/monitoring/logs/log-backends.md
checked: '2026-11-29'
commit: 0892fb688d964a9131dc04472eca95332d4684a7
sources:
- repo: loki
  path: vendor/github.com/grafana/dskit/server/server.go
  lines: 215-217
  ref: v3.7.9
  commit: d3b4a2f76bfc5625abee7ceb00b8896fa3c31549
- repo: loki
  path: pkg/validation/limits.go
  lines: 58, 376-377
  ref: v3.7.9
  commit: d3b4a2f76bfc5625abee7ceb00b8896fa3c31549
- repo: loki
  path: LICENSE
  lines: 1-2
  ref: origin/main
  commit: 08d643947d05b3846586fe0675682097a2bc715e
- repo: elasticsearch
  path: x-pack/plugin/logsdb/src/main/java/org/elasticsearch/xpack/logsdb/SyntheticSourceLicenseService.java
  lines: 44-53
  ref: v8.17.0
  commit: 2b6a7fed44faa321997703718f07ee0420804b41
- repo: VictoriaLogs
  path: docs/victorialogs/cluster.md
  lines: 139-155
  ref: v1.53.0
  commit: 915d91904bf7f5be66ab00f88947ae7fc1431acc
- repo: VictoriaLogs
  path: LICENSE
  lines: 1-3
  ref: origin/master
  commit: 3474fcce2900dd9027d8ea61ab2a3588d4650a62
unpinned: 3
---

# docs/monitoring/logs/log-backends.md

Les chiffres du banc (disque, CPU, latences, RAM) sont des mesures propres de l'auteur, non reproductibles ici : seule leur cohérence arithmétique a été vérifiée (6x = 0,94/0,157, 10x = 183/19, 4x = 0,65/0,157, 7x = 131/19, 3x = 52/19, +27 % = 13,5/10,6, 4,4x = 0,65/0,149, 2,7x = 0,40/0,149, 2 minutes = 10M/79k et 10M/84k, "ES devant sur 5 requêtes sur 6" vs ClickStack, "1,2 Ko par ligne" = 11,8 Go/10M). Tout est cohérent. Aucun ERROR ni OUTDATED trouvé.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/monitoring/logs/log-backends.md:93 | `"index.sort.field": ["@timestamp"],` dans l'extrait de template, sans mapping de `@timestamp` | L'extrait copié tel quel ne permet pas d'indexer un document : ES 8.17.0 répond `{"error":{"root_cause":[{"type":"illegal_argument_exception","reason":"unknown index sort field:[@timestamp]"}]...` au premier `POST fc-1/_doc` (le `PUT _index_template` est accepté). Il manque `"@timestamp": {"type": "date"}` dans `properties`. L'extrait est annoncé comme tel (`extrait`), d'où IMPRECISE. |
| IMPRECISE | docs/monitoring/logs/log-backends.md:71 | "Loki ferme la connexion d'une requête plus longue sans réponse d'erreur, `curl` affiche alors un code `000`" | Défaut 30s confirmé : `f.DurationVar(&cfg.HTTPServerWriteTimeout, "server.http-write-timeout", 30*time.Second, "Write timeout for HTTP server")` (`vendor/github.com/grafana/dskit/server/server.go:217 @ v3.7.9`). Le read timeout vaut aussi 30s (ligne 215) et `query_timeout` 1m (`pkg/validation/limits.go:58 @ v3.7.9`: `DefaultPerTenantQueryTimeout = "1m"`). Le comportement "pas de réponse, code 000" est la sémantique de `net/http` `WriteTimeout`, non rejoué sur un Loki réel : source missing. |

## Vérifié sans écart

- `http_server_write_timeout` et `http_server_read_timeout` par défaut à 30s : `docs/sources/shared/configuration.md @ v3.7.9` : `[http_server_write_timeout: <duration> | default = 30s]`.
- Les 3 clés du bloc `loki.yaml` existent (`server.http_server_write_timeout`, `server.http_server_read_timeout`, `limits_config.query_timeout`).
- Synthetic source / LogsDB : Enterprise sur ES 8.17.0 : `static final LicensedFeature.Momentary SYNTHETIC_SOURCE_FEATURE = LicensedFeature.momentary(... License.OperationMode.ENTERPRISE` (`SyntheticSourceLicenseService.java:44-47 @ v8.17.0`). Toujours Enterprise sur main (`LogsdbLicenseService.java:47 @ origin/main`). Sans licence, repli sur source stockée : confirmé par le test (index `index.mode: logsdb` créé en Basic avec `"_source":{}`).
- Loki AGPL (`GNU AFFERO GENERAL PUBLIC LICENSE Version 3`), VictoriaLogs Apache 2.0, HyperDX MIT (`MIT License Copyright (c) 2023 DeploySentinel, Inc.`).
- VictoriaLogs : pas de réplication entre nœuds de stockage : `vlinsert doesn't replicate incoming logs among vlstorage nodes` (`docs/victorialogs/cluster.md:141 @ v1.53.0`), HA par double alimentation (`vlagent receives and replicates logs to two VictoriaLogs clusters`, ligne 128). Pas de stockage objet natif (backup S3/GCS via rclone seulement, `README.md:473`). `_stream_fields` existe (`CHANGELOG.md:1148`).
- ClickStack : schéma `otel_logs` avec `Map(LowCardinality(String), String)` et index `bloom_filter` / `tokenbf_v1` (`docker/clickhouse/local/init-db-e2e.sh:28-161 @ origin/main`).
- Blog ClickHouse (2026-05-22) : `4.95× less in ClickHouse`, nœud 32 vCPU, 1/10/50 milliards, ES tuné `best_compression` + index sort + force merge, froid 4,13x à 6,20x, chaud `1.69× faster in ClickHouse` à 50B, chargement `under 4 hours` vs `multiple days (~5 days)`, LogsDB non testé, synthetic `_source` cité comme option Enterprise, aucun chiffre de CPU d'ingestion. Le billet donne un ratio chaud de 1,69x à 2,62x : "1,7 fois" est le chiffre à 50B, exact.
- Versions du banc (Loki 3.7.9, VictoriaLogs 1.53.0, ES 8.17.0) existent (tags). Plus récents au 2026-11-29 : Loki v3.7.11, VictoriaLogs v1.55.0, ES 9.x : le banc ne se dit pas à jour, pas d'écart de fait.
- Non sourçable (mesures propres) : tous les tableaux de latence et de RAM, "match_only_text passe de 17 ms à 6,6 s", "msg à 0,51", "perdu 23 % des lignes" (page log-collectors, hors périmètre), "moins de 0,2 cœur" des collecteurs.

## Tests

- Clones : `grafana/loki`, `elastic/elasticsearch`, `hyperdxio/hyperdx` clonés en `--filter=blob:none` dans `~/Documents/work/src` ; `git show <tag>:<path>` pour chaque lecture.
- `docker run docker.elastic.co/elasticsearch/elasticsearch:8.17.0` (single-node, sécurité off) : `PUT _index_template` du bloc JSON : OK ; indexation d'un document `fc-1` : échec `unknown index sort field:[@timestamp]` ; `PUT fc-2` avec `index.mode: logsdb` sur licence de base : index créé, `_source` stocké (`"_source":{}`). Conteneur arrêté ensuite.
- Blog ClickHouse lu via WebFetch ; Loki non lancé (pas de test du code 000).

Tally: claims=38 ERROR=0 OUTDATED=0 IMPRECISE=2
