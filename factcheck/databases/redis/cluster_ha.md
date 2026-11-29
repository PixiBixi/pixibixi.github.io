---
article: docs/databases/redis/cluster_ha.md
checked: '2026-11-29'
commit: 59fc0aa175f829fe3dac23d856e4bdffac97f992
sources:
- repo: redis
  path: src/replication.c
  lines: 4625-4672 (roleCommand)
  ref: origin/unstable
  commit: 15d19442c4cd02add8763c858b19d549684eada9
- repo: redis
  path: src/config.c
  lines: '4300'
  ref: origin/unstable
  commit: 15d19442c4cd02add8763c858b19d549684eada9
- repo: redis
  path: sentinel.conf
  lines: 1-6
  ref: origin/unstable
  commit: 15d19442c4cd02add8763c858b19d549684eada9
- repo: redis
  path: src/sentinel.c
  lines: '88'
  ref: origin/unstable
  commit: 15d19442c4cd02add8763c858b19d549684eada9
- repo: redis
  path: LICENSE.txt
  lines: 1-12
  ref: origin/unstable
  commit: 15d19442c4cd02add8763c858b19d549684eada9
- repo: haproxy
  path: doc/configuration.txt
  lines: 12066-12098
  ref: origin/master
  commit: c2852d5b7c27fb93abc1cfb3246e6e172481ca17
- repo: phpredis
  path: redis_session.c
  lines: '91'
  ref: origin/develop
  commit: 4f3bdbde704dbc59e9105bfeadf2789d0c89ac69
- repo: phpredis
  path: redis_sentinel.stub.php
  lines: 1-12
  ref: origin/develop
  commit: 4f3bdbde704dbc59e9105bfeadf2789d0c89ac69
- repo: predis
  path: README.md
  lines: 339-365
  ref: origin/main
  commit: 2fb877b7757718de1fe3fd90377463b5e674d15f
- repo: predis
  path: src/Connection/Replication/SentinelReplication.php
  lines: 273-300
  ref: origin/main
  commit: 2fb877b7757718de1fe3fd90377463b5e674d15f
- repo: redis-py
  path: redis/sentinel.py
  lines: 245-248
  ref: origin/master
  commit: 7ec0553cdb4b77a0a6fda44d4ed652df52bb54a1
unpinned: 3
---

# docs/databases/redis/cluster_ha.md

Article daté du 2026-10-26 (dernier commit), pas de front matter de date. Freshness : Redis 8.x courant (LICENSE tri-licence OK), Debian 13 vérifié par `apt-cache policy` en conteneur.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/databases/redis/cluster_ha.md:246 | "un ancien master qui revient se déclare `role:master` quelques instants avant que Sentinel le reconfigure en replica : HAProxy peut alors lui envoyer des écritures qui seront perdues" | Le fenêtre existe (testé : après `sentinel failover`, redis1 reste `role:master` ~5 s et HAProxy le garde UP à côté du nouveau master). Mais avec `min-replicas-to-write 1`, que l'article configure, l'ancien master refuse les écritures : `NOREPLICAS Not enough good replicas to write.` (observé à chaque tentative pendant la fenêtre, puis `OK` une fois redis1 passé replica). Les écritures ne sont perdues que si l'ancien master croit encore avoir un replica à jour (partition réseau, jusqu'à `min-replicas-max-lag` 10 s). L'article ne dit pas que sa propre config transforme la perte silencieuse en erreur. Source : `src/config.c:4342` `createIntConfig("min-replicas-to-write", "min-slaves-to-write", ...)` + run. |
| IMPRECISE | docs/databases/redis/cluster_ha.md:288 | "Le backend HAProxy `redis_write` ne garde que ce nœud UP." | Vrai à l'état stable, faux pendant la bascule : mesuré avec la config de l'article, ancien et nouveau master sont `role:master` en même temps jusqu'à la reconfiguration de l'ancien (~5 s), donc 2 serveurs UP en `redis_write` (balance roundrobin par défaut). Voir ligne 246. |
| IMPRECISE | docs/databases/redis/cluster_ha.md:246 | "HAProxy suit le nouveau master au plus 1s après sa promotion par Sentinel" | `inter 1s` avec `fall 1 rise 1` borne la détection à environ 1 s, mais le check réussit seulement quand le nouveau master répond `role:master`, et il refuse les écritures (`NOREPLICAS`) tant que les autres nœuds ne sont pas reconfigurés comme ses replicas (`min-replicas-to-write 1`). Les écritures ne passent donc pas "au plus 1s" après la promotion (observé : plusieurs secondes d'erreurs). |
| IMPRECISE | docs/databases/redis/cluster_ha.md:267 | "`down-after-milliseconds` à 1000 promeut un nouveau master après 1s sans réponse" | 1000 ms = délai pour passer `+sdown`. Le failover complet vient après (odown, élection, `SENTINEL_MAX_DESYNC` 1000 ms de délai aléatoire, promotion). Mesuré avec 3 Sentinels et `DEBUG sleep` : `+sdown` à 15.006, `+promoted-slave` à 16.210, soit ~1.2 s après le sdown, ~2 s après le début du blocage. Source : `src/sentinel.c:88` `#define SENTINEL_MAX_DESYNC 1000`. |

## Tests

Tous les tests en conteneurs jetables (`docker run --rm`), scripts dans le dossier scratchpad `work/redis-cluster-ha/`.

- Debian 13 (`debian:trixie`, `apt-cache policy`) : `redis-server` 5:8.0.2-3, `valkey-server` 8.1.1, `haproxy` 3.0.11, `php-redis` 6.2.0. Confirme "redis-server en 8.0 et valkey-server en 8.1" : OK.
- 3 conteneurs `redis:8` (Redis 8, réseau 10.10.10.0/24, IPs de l'article) avec les `redis.conf` et `sentinel.conf` de l'article (`bind 10.10.10.N 127.0.0.1 -::1`, `requirepass`, `masterauth`, `min-replicas-*`, `replicaof`, `sentinel monitor mymaster 10.10.10.1 6379 2`, `auth-pass`, `down-after-milliseconds 1000`) : démarrent, `role` sur redis1 renvoie `master`, offset, puis 2 replicas `[ip, port, offset]`, conforme à l'exemple. Sur redis2 : `master_link_status:up`, `master_host:10.10.10.1`, offset positif : OK.
- Replica non joint : `redis-cli role` renvoie `slave / 10.10.10.1 / 6379 / connect / -1` (observé sur redis2 quand redis1 était absent) : conforme au "4e champ `connect` avec un offset à `-1`" (`replication.c:4663`).
- Sentinel : `num-other-sentinels 2`, `quorum 2`, `num-slaves 2`, `sentinel myid` écrit dans `sentinel.conf` : OK.
- `redis-cli -p 26379 sentinel failover mymaster` puis `get-master-addr-by-name` : le master passe sur redis2, redis3 reçoit `replicaof 10.10.10.2 6379` dans son `redis.conf`, redis1 devient `slave` avec `replicaof 10.10.10.2 6379` réécrit : OK.
- `DEBUG sleep` sur le master avec `enable-debug-command local` : failover ~2 s après le début du blocage (voir ligne 267).
- HAProxy 3.0 (`haproxy:3.0`) : config de l'article (backends `redis_read`/`redis_write`, frontends avec `tcpka`, `tcplog`, `logasap`) valide (`haproxy -c`), écriture via 6380 et lecture via 6381 OK. `option logasap` toujours documentée (`doc/configuration.txt:12066`).
- Non exécuté : `session.save_handler`/`save_path` phpredis (pas de PHP), Predis, redis-py. Vérifiés par lecture de source : phpredis n'expose que `PS_OPEN_FUNC(redis)` et `PS_OPEN_FUNC(rediscluster)` pour les sessions, `RedisSentinel` existe en classe (`redis_sentinel.stub.php`), `auth` est un paramètre de `save_path`, plusieurs hôtes répartis par `weight` (`redis_session.c:104-129`). Predis : `replication => sentinel`, `service`, `parameters.password` conformes au README (`README.md:356-365`), et le password n'est pas propagé aux connexions Sentinel (`SentinelReplication.php:284-291`, correct pour un Sentinel sans mot de passe). redis-py : `Sentinel(..., socket_timeout=...)`, `master_for`, `slave_for` conformes à `redis/sentinel.py:245-248`.
- Source seule, confirmés : `replicaof` alias `slaveof` (`config.c:4455`), `enable-debug-command` IMMUTABLE (`config.c:4300`, restart nécessaire), `min-replicas-max-lag` défaut 10, `protected-mode no` dans `sentinel.conf` (ligne 6) et `server.protected_mode = 0` (`sentinel.c:499`), défaut `down-after-milliseconds` 30000 (`sentinel.conf:133`), `resolve-hostnames no` par défaut (ligne 345), licence RSALv2/SSPLv1 puis AGPLv3 au choix depuis Redis 8 (`LICENSE.txt`).
- Non sourcé (3, comptés dans `unpinned`) : "Valkey, fork BSD maintenu par la Linux Foundation" ; `resolve-hostnames` "Redis 6.2+" (code présent, version d'introduction non vérifiée par `git tag --contains`) ; `replicaof` "depuis Redis 5.0" (idem). Source missing : aucun clone Valkey, non validé.

Tally: claims=44 ERROR=0 OUTDATED=0 IMPRECISE=4
