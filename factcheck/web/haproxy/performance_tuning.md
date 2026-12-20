---
article: docs/web/haproxy/performance_tuning.md
checked: '2026-12-20'
commit: f856d53d3b91358242c3d47d510a74d7dae70aae
sources:
- repo: haproxy
  path: doc/configuration.txt
  lines: cpu-affinity 2270, cpu-policy 2293, cpu-set 2454, max-threads-per-group 3091,
    nbthread 3114, maxconn 3950, tune.* 4207-5776, shards 18082, ocsp-update 32488
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: doc/configuration.txt
  lines: cpu-policy 2226 (default performance), tune.bufsize.small 4065
  ref: v3.3.0
  commit: 7832fb21fe2dd11ce44e996d8e86802731b871b2
- repo: haproxy
  path: doc/configuration.txt
  lines: tune.runqueue-depth 5922-5928, tune.comp.maxlevel 4629
  ref: v3.5.0
  commit: cf7df90c5e5f6e0629cfe1626be938c5739a8385
- repo: haproxy
  path: doc/configuration.txt
  lines: tune.runqueue-depth 5513-5521
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
unpinned: 10
---

# docs/web/haproxy/performance_tuning.md

Article ajouté le 2026-04-20 (premier commit). Fraicheur : dernier HAProxy stable lu = 3.4.0 (3.4.7 en image Docker), master = 3.5-dev14. Les affirmations de version (3.0, 3.2, 3.3, 3.4) ont été recoupées avec les `configuration.txt` des tags correspondants.

Non sourcés (unpinned, 2) : les chiffres `openssl speed` C4a/C4d et les prix GCP spot (non reproductibles ici), et la page Google Cloud lue via WebFetch pour le type de CPU (`https://docs.cloud.google.com/compute/docs/general-purpose-machines`, hors clone).

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/web/haproxy/performance_tuning.md:396 (aussi :402, :472) | « C4d (x86 Emerald Rapids) » | C4D tourne sur AMD EPYC Turin, pas Intel Emerald Rapids (Emerald Rapids est la génération de C4). Un lecteur qui reproduit le benchmark ou raisonne sur AVX-512/AES-NI Intel se trompe de plateforme. Source : « C4D VMs are powered by the fifth generation AMD EPYC Turin processor and » ; « All other instances use the 5th generation Intel Emerald Rapids » (C4) ; `https://docs.cloud.google.com/compute/docs/general-purpose-machines` |
| ERROR | docs/web/haproxy/performance_tuning.md:1022 | `HAProxyRetryHigh` seuil « >10/s » | Le seuil est un ratio : retries / connection attempts supérieur à 5 % pendant 5 min, avec attempts > 1/s. Source : `rules/haproxy.rules.yml:410-416 @ local clone fc0028af` : `haproxy:backend_retries:rate5m / (haproxy:backend_connection_attempts:rate5m > 0) > 0.05 and haproxy:backend_connection_attempts:rate5m > 1`, `for: 5m` |
| OUTDATED | docs/web/haproxy/performance_tuning.md:1010 | « 40 alertes, 20 recording rules » | Le dépôt contient 50 alertes (`rg -c '^\s+- alert:' rules/haproxy.rules.yml` = 50) et 23 recording rules (`rg -c 'record:' rules/haproxy.records.yml` = 23), HEAD fc0028af du 2026-10-21 |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:1016-1025 | noms d'alertes `HAProxyProcessConnectionsSaturation`, `HAProxyFrontendSessionSaturation`... | Les alertes s'appellent `HAproxy...` (p minuscule), pas `HAProxy...`. Les noms d'alerte sont sensibles à la casse : un lecteur qui cherche ou filtre sur le nom de l'article ne trouve rien. Source : `rules/haproxy.rules.yml:85 @ fc0028af` : `- alert: HAproxyProcessConnectionsCritical` |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:219 | « Si `-m` est défini, HAProxy calcule automatiquement le `maxconn` » | Condition oubliée : seulement si `maxconn` n'est pas posé. Source : `doc/configuration.txt:3964-3968 @ v3.4.0` : « If maxconn value is not set, it will be automatically calculated based on the current file descriptors limits [...] then automatic value will be possibly reduced by "fd-hard-limit" and by memory limit, if the latter was enforced via "-m" command line option. » |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:261 | `tune.bufsize.small` « (3.4+) » | `tune.bufsize.small` existe déjà en 3.3 (utilisé seulement pour les en-têtes de réponse HTTP/3, défaut 1024). Ce qui est 3.4 : `option use-small-buffers` (files d'attente, L7 retries, checks) et `tune.bufsize.large`. Source : `doc/configuration.txt:4065-4073 @ v3.3.0` : « For the moment, it is used only by HTTP/3 protocol to emit the response headers. » |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:259 | « Chaque connexion consomme 2 × `bufsize` de RAM », « environ 37 GB » | Le 2x est un minimum (buffers de requête et réponse du stream, plus ceux des muxes), donc non sourcé comme exact. Les 37 GB sont des GiB : 300000 x 2 x 65536 = 39,3 GB décimaux = 36,6 GiB. Source manquante pour le 2x dans `doc/configuration.txt @ v3.4.0` (seule consigne : « At least the global maxconn parameter should be decreased by the same factor as this one is increased. ») |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:451 | `allow-0rtt` « il faut aussi que le client négocie l'ALPN » | Vrai, mais le 0-RTT en TCP/TLS n'est supporté qu'avec OpenSSL (pas les autres bibliothèques TLS). Source : `doc/configuration.txt:17239-17241 @ v3.4.0` : « With TCP/TLS, 0rtt is only supported with OpenSSL, and requires that the client sends an ALPN, otherwise the early data won't be considered before the handshake happens. » |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:732 | « Avec `aggressive` comme avec `always`, `timeout http-keep-alive` reste bas » | La doc ne fait cette recommandation que pour `always`. Source : `doc/configuration.txt:9151-9153 @ v3.4.0` : « It is recommended that the "http-keep-alive" timeout remains low in this mode so that no dead connections remain usable. » |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:630 | `/etc/security/limits.d/haproxy.conf` pour 200000 nofile | `limits.d` (PAM) ne s'applique pas à un service systemd, qui lit `LimitNOFILE`. Sans effet nuisible, car HAProxy relève lui-même son `ulimit-n` à partir de `maxconn` (`doc/configuration.txt:3958-3960 @ v3.4.0` : « The process soft file descriptor limit [...] is automatically adjusted according to provided maxconn. »), borné par `fs.nr_open` |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:687 | « le kubelet refuse alors tout sysctl `net.*` passé par `securityContext.sysctls` » | Le rejet hostNetwork vaut pour les sysctls de l'allowlist statique par défaut, pas pour ceux d'une allowlist admin (`--allowed-unsafe-sysctls`). Source : `pkg/kubelet/sysctl/allowlist.go @ origin/master` : « This check is only possible for sysctls on the static default allowlist, not those on the custom allowlist provided by the admin. » |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:394 | « facteur 15 à 40 le nombre de handshakes par seconde » | Le facteur 15 (x86) à 40 (ARM) est ECDSA P-256 contre RSA 2048 (14,95 et 40,4 avec les chiffres du tableau). Contre RSA 4096 l'écart est 90x (x86) à 270x (ARM). La phrase ne dit pas de quel RSA il s'agit |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:954 | niveau 1 « ratio de compression modeste (environ 60 %) » | Chiffre non sourcé, source missing. Le défaut 1 est confirmé : `doc/configuration.txt:4087-4089 @ v3.3.0` « The default value is 1. » |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:129 | « Au-delà de 32 CPUs, on le charge avec `lua-load-per-thread` » | Seuil de 32 non sourcé, source missing. La doc ne donne aucun seuil : `lua-load` « will not scale well if a lot of Lua calls are performed, as only one thread may be running on the global state at a time » (`doc/configuration.txt:2997-2999 @ v3.4.0`) |
| IMPRECISE | docs/web/haproxy/performance_tuning.md:396-409 | tableaux `openssl speed` C4a/C4d, prix spot, ratios | Les chiffres bruts ne sont pas vérifiables (source missing). Les calculs dérivés sont justes : 69200/4629 = 14,95 ; 50900/1261 = 40,4 ; 4629/761 = 6,1 et 1261/191 = 6,6 ; 100000/761 = 131 et 100000/191 = 524 cœurs ; 5131/4545 = +13 % ; 343/113 = 3,0x |

## Vérifié sans écart (extrait)

- `nbproc` supprimé en 2.5, démarrage en échec : `src/cfgparse-global.c:574-575 @ v2.5.0` : « nbproc is not supported any more since HAProxy 2.5 ». Rejoué en 3.2.26 : `[ALERT] ... nbproc is not supported any more since HAProxy 2.5`.
- Défauts `cpu-policy` : `first-usable-node` en 3.2 (`doc/configuration.txt:2211 @ v3.2.0`), `performance` en 3.3 et 3.4 (« with "performance" being the default one »). Seuil 80 % et `efficiency`, `resource`, `none`, `group-by-cluster` conformes.
- `cpu-affinity` 3.4 (absent de 3.3), valeurs et défaut `auto`, option `loose`/`auto` de `per-group` conformes. `threads-per-core` arrive en 3.4-dev2 (`3671652bc`), rejeté en 3.2.
- Limites : MAX_TGROUPS 16 et MAX_THREADS 4x64=256 en 2.7 à 3.1, 32 groupes et 16x64=1024 en 3.2 (`include/haproxy/defaults.h`). Note : la doc 3.4 de `thread-groups` dit encore « defaults to 16 », le code dit 32.
- `max-threads-per-group` 3.4, défaut 16, max 64. `shards` : défaut `by-group` depuis 2.8 (`0e875cf29`, 2023-04-23), `by-thread`/`<n>` comme décrit, rembobinage au nombre de threads (`listener.c:1795-1797`).
- `tune.maxrewrite` : `MAXREWRITE 1024`, ramené à `bufsize/2` si supérieur (`src/haproxy.c:2452-2453`). `tune.http.maxhdr` 101. `tune.ssl.cachesize` ~200 octets/bloc. `tune.pool-low-fd-ratio` 20, `high` 25. `tune.h2.*` : `max-total-streams` 3.0, `max-rst-at-once`, `rq-load`, `log-errors` 3.4. `tune.idle-pool.shared full` 3.4. `tune.listener.multi-queue fair` 2.8 (`84fe1f479`, v2.8-dev8).
- `option redispatch 1` (chaque retry, défaut -1 = dernier), `error-limit` 10, `on-error` défaut `fail-check`, codes layer7 100-499, 501, 505, `hash-balance-factor` (0 = off, plage conseillée 125-200), `pool-purge-delay` défaut 5s (donc l'exemple ne règle rien), `maxsslconn` compte 2 côtés, pas de zstd en 3.3/3.4, `tune.notsent-lowat` Linux seulement, `tune.sched.low-latency` défaut off.
- OCSP : `ocsp-update.mode` global depuis 3.0, crt-list 2.8, crt-store 3.0, `bind ... ocsp-update on` rejeté. Let's Encrypt (arrêt OCSP 2025) cohérent avec les annonces connues, non rejoué.
- Kubernetes : `ip_local_port_range` safe, `tcp_fin_timeout` safe avec kernel 4.6+ (`TCPFinTimeoutNamespacedKernelVersion = "4.6"`), ajouté en v1.29.0 (`1132fd0afdf`), `tcp_max_syn_backlog` absent de la liste safe.
- Cilium : netkit kernel 6.8+, « This is a beta feature », VXLAN 50 octets. Linux : `tcp_tw_reuse` défaut 2 (loopback), `TCP_TIMEWAIT_LEN (60*HZ)`, `tcp_fin_timeout` = FIN_WAIT_2 orphelin.

## Tests

- `docker run --rm haproxy:3.4` et `haproxy:3.2` (3.4.7 et 3.2.26), `haproxy -c -f` sur l'exemple complet (section « Exemple complet ») : valide sur 3.4 et 3.2, seul warning `log format ignored for frontend 'http_front' since it has no log address` (pas de `log` dans le frontend avec `option httplog`).
- Même commande sur un fichier regroupant tous les snippets 3.4 (`nbthread`, `cpu-map auto:1/1-4`, `cpu-set drop-cpu`, `tune.listener.default-shards`, `tune.bufsize.large`, `tune.h2.*` avec `rq-load auto min 15`, `tune.idle-pool.shared full`, `tune.pool-*`, `use-small-buffers`, `wait-for-body ... use-large-buffer`, `wait-for-handshake`, `allow-0rtt`, `retry-on 0rtt-rejected`, `shards by-group`, dual-cert, crt-list `[ocsp-update on]`, crt-store `load crt ... ocsp-update on` + `"@web/mysite.pem"`, `default-server ... observe layer7 error-limit 3 on-error mark-down`, `hash-type consistent sdbm avalanche`) : valide. Un premier essai a échoué par ma faute (même certificat chargé 3 fois avec des paramètres différents), corrigé.
- `cpu-policy performance threads-per-core 1` + `cpu-affinity per-group loose` : valide en 3.4.7 ; en 3.2.26 : `'cpu-policy' cannot handle unexpected argument 'threads-per-core'` et `unknown keyword 'cpu-affinity'`, cohérent avec « 3.4+ ».
- `nbproc 2` en 3.2.26 : refusé (voir plus haut).
- `bind ... ssl crt mysite.pem ocsp-update on` en 3.4.7 : `unknown keyword 'ocsp-update'`, confirme l'encadré danger.
- `haproxy -c -dc -f` (3.4.7) : affiche CPUs retenus, clusters, thread groups et quitte. `haproxy -dc -f` sans `-c` : toujours en cours après 3 s (`timeout` sortie 124), confirme qu'il démarre un process. Le test du conflit de bind n'a pas abouti (conteneur bloqué, arrêté), non vérifié.
- `openssl speed`, benchmarks C4a/C4d, prix GCP : non rejoués (instances GCP indisponibles), marqués source missing.
- Non rejoués : les sysctls et le comportement kernel (lus dans la doc et le code Linux, pas exécutés).

Tally: claims=96 ERROR=2 OUTDATED=1 IMPRECISE=12

## Passe 2026-12-20 : ajouts HAProxy 3.5 (commit f23befb3)

Seules les lignes ajoutées par `f23befb3` ont été vérifiées, contre `v3.5.0` et `v3.4.0`.

Non sourcé (unpinned, +1) : les tableaux SLZ/zlib (ratios, req/s, RSS) sont des mesures de l'auteur, pas rejouées dans cette passe.

- `tune.runqueue-depth` à 280 par défaut depuis la 3.5, entre 35 et 280 selon le nombre de threads avant (l.764) : `doc/configuration.txt:5922-5928 @ v3.5.0` (`The default value is 280`) et `doc/configuration.txt:5513-5521 @ v3.4.0` (`The default value depends on the number of threads but sits between 35 and 280`). Sans écart.
- "HAProxy 3.5 ne supporte toujours pas zstd" : aucune occurrence de `zstd` dans `doc/configuration.txt @ v3.5.0`. Sans écart.

Tally (passe 2026-12-20) : claims=2 ERROR=0 OUTDATED=0 IMPRECISE=0, plus 1 bloc non rejoué
