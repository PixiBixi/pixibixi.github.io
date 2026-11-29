---
article: docs/monitoring/logs/log-collectors.md
checked: '2026-11-29'
commit: bdf514b7441b7b1d0c13ed86b52e26eb63a50f7a
sources: []
unpinned: 13
---

# docs/monitoring/logs/log-collectors.md

Les mesures (débits, CPU, RAM, 77 %, 23 %, 64 %, 2 lignes sur 900 000, versions Vector 0.61.0) viennent du banc de l'auteur : "source missing", non revérifiées (pas de clone Vector, pas de rejeu du banc). Elles sont comptées dans `unpinned`. Seule la cohérence interne du tableau et du texte a été contrôlée.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/monitoring/logs/log-collectors.md:25 | "La métrique à suivre est `fluentbit_input_ingestion_paused`" (pour détecter la perte) | `fluentbit_input_ingestion_paused` n'est mise à 1 que quand l'input est mis en pause (donc quand `storage.pause_on_chunks_overlimit` agit, c'est-à-dire le réglage correctif). Dans le scénario décrit (éviction, pause off) elle reste à 0 et une alerte dessus ne sonne jamais. L'éviction incrémente `fluentbit_output_dropped_records_total` (par output), c'est la métrique qui détecte la perte. `src/flb_input.c:3094-3105 @ origin/master`: `static void flb_input_ingestion_paused(...) { ... cmt_gauge_set(ins->cmt_ingestion_paused, cfl_time_now(), 1,`. `src/flb_input_chunk.c:649-654 @ origin/master`: `cmt_counter_add(output_plugin->cmt_dropped_records, cfl_time_now(), dropped_record_count,`. `src/flb_output.c:2172-2173 @ origin/master`: `"output", "dropped_records_total",` |
| IMPRECISE | docs/monitoring/logs/log-collectors.md:27 | "`storage.pause_on_chunks_overlimit` met la lecture en pause quand le buffer est plein, au lieu de laisser l'output faire de la place" | La pause se déclenche sur la limite globale `storage.max_chunks_up` (défaut 128 chunks en mémoire, section `[SERVICE]`), pas sur `storage.total_limit_size`. Le seuil réel est donc atteint bien avant 1 Go de disque, et l'extrait de config ne montre pas ce paramètre qui pilote le comportement. `src/flb_input_chunk.c:2880-2882 @ origin/master`: `if (i->storage_pause_on_chunks_overlimit == FLB_TRUE) { if (storage->cio->total_chunks_up >= storage->cio->max_chunks_up) {`. `include/fluent-bit/flb_storage.h`: `#define FLB_STORAGE_MAX_CHUNKS_UP  128`. Docs: `administration/backpressure.md:92 @ origin/master`: "If `storage.pause_on_chunks_overlimit` is set to `on` for an input plugin, the input plugin will stop both memory buffering and filesystem buffering until more memory becomes available." |
| ERROR | docs/monitoring/logs/log-collectors.md:60 | "OTel Collector demande 4 fois la RAM de Fluent Bit" | Faux à 5000 lignes/s dans le tableau de l'article même : OTel 413 MiB contre Fluent Bit 646 MiB (évince) et 696 MiB (pause), soit moins de RAM pour OTel. Le facteur 4 n'existe qu'à 500/s (387 contre 97 MiB, avec pause ; 6x contre 65 MiB sans). Condition non dite, un lecteur qui dimensionne à 5000/s se trompe. Source : tableau l.53-56 de l'article. |
| IMPRECISE | docs/monitoring/logs/log-collectors.md:60 | "Fluent Bit reste le plus sobre en régime permanent" | Vrai pour la RAM à 500/s et pour le CPU à 5000/s (19-23 % contre 21 % Vector, 28 % OTel : écart faible). Faux pour la RAM à 5000/s (646-696 MiB contre 192 MiB Vector, 413 MiB OTel). Source : tableau l.53-56 de l'article. |
| IMPRECISE | docs/monitoring/logs/log-collectors.md:60 | "À un débit réaliste par nœud, les 3 collecteurs coûtent moins de 0,2 cœur" | Vrai à 500/s (max 18 %), faux à 5000/s (19 à 28 % d'un cœur, dont les 3 collecteurs au-dessus de 0,19 et OTel à 0,28). Le débit "réaliste" n'est pas défini. Source : tableau l.53-56 de l'article. |
| IMPRECISE | docs/monitoring/logs/log-collectors.md:64 | "vlagent ... recolle les lignes CRI partielles, parse le JSON et le niveau de log" | Le niveau n'est extrait que pour le format klog (lignes commençant par `I`, `W`, `E`, `F`). Pour du JSON, seuls `_msg` et `_time` sont mappés (`message`, `msg`, `log` / `time`, `timestamp`, `ts`) : le niveau pino numérique n'est pas converti en chaîne, ce que la chaîne des 3 autres collecteurs fait. `app/vlagent/kubernetescollector/processor.go:300-308 @ origin/master`: `case 'I', 'W', 'E', 'F': fields, ok := tryParseKlog(`. `docs/victorialogs/vlagent.md:120-126 @ origin/master`: "`vlagent` automatically parses JSON logs and maps well-known fields to" `_msg` et `_time`. |
| IMPRECISE | docs/monitoring/logs/log-collectors.md:64 | "pas d'allowlist par image, pas de filtre sur le contenu et pas de multiline applicatif" | Confirmé pour l'image (champs filtrables : container_name, pod_name, pod_node_name, pod_namespace, pod_ip, container_id, labels et annotations pod/node/namespace) et pour le contenu (filtre appliqué avant lecture des fichiers). Nuance : l'allowlist par namespace ou label est faisable en niant la condition dans `excludeFilter`, donc "allowlist de namespaces" se reproduit, ce que la phrase ne dit pas. `app/vlagent/kubernetescollector/kubernetes.go:28-30 @ origin/master`: "The filter is applied to container metadata fields (e.g., kubernetes.pod_namespace, kubernetes.container_name) before reading the log files." Aucune occurrence de multiline dans `app/vlagent`. |
| IMPRECISE | docs/monitoring/logs/log-collectors.md:53 | Versions Fluent Bit 5.2.0 et OTel Collector contrib 0.165.0 | Versions mesurées, correctes à la date du banc mais dépassées : `v5.2.1` (Fluent Bit) et `v0.166.0` (contrib) existent dans les clones locaux. L'article ne date pas la mesure. Vector 0.61.0 : source missing (pas de clone). |

## Claims vérifiés sans écart

- `[warn] [input chunk] chunk '...flb' evicted from output queue to make room under storage.total_limit_size: input=tail.0 > output=http.0 (out_id=0), bytes=..., limit=...` : message exact, niveau `flb_warn`, variante sans `task_id` (`src/flb_input_chunk.c:628-636 @ origin/master`). L'éviction visite les chunks de l'input dans l'ordre de liste, donc les plus anciens d'abord.
- `storage.pause_on_chunks_overlimit` est une propriété d'input, défaut `false` (`src/flb_input.c:208`). `storage.total_limit_size` est une propriété d'output (`src/flb_output.c:1771`), `Workers` aussi (`:1794`). `threaded` existe côté input (`src/flb_input.c:213`).
- `fluentbit_input_records_total` (`src/flb_input.c:1670`) et `fluentbit_output_proc_records_total` (`src/flb_output.c:2132`) existent.
- `containerLogMaxSize` et `containerLogMaxFiles` sont bien les noms de champs kubelet (`types.go:738,743`).
- `-kubernetesCollector.excludeFilter` existe (`kubernetes.go:28`).
- Cohérence interne : 77 % / 15,6k et 100 % / 36,3k identiques entre texte et tableau ; 5000/s x 180 s = 900 000 lignes ; 23 % de perte = 100 - 77.

## Tests

- `git fetch` puis lecture via `git show origin/<branch>:<path>` sur fluent-fluent-bit, fluent-fluent-bit-docs, VictoriaLogs, kubernetes, opentelemetry-collector-contrib (tags uniquement).
- Aucun snippet exécuté : l'extrait `fluent-bit.conf` n'a pas été lancé en conteneur (pas de docker run, vérification par lecture du code des propriétés).
- Banc de mesure non rejoué ; clone Vector absent, non cloné.
- Freshness : `git tag --sort=-creatordate` dans fluent-fluent-bit (v5.2.1) et opentelemetry-collector-contrib (v0.166.0).

Tally: claims=24 ERROR=2 OUTDATED=0 IMPRECISE=6
