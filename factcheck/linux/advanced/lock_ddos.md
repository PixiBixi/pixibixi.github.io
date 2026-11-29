---
article: docs/linux/advanced/lock_ddos.md
checked: '2026-11-29'
commit: 92ccd4bb9c1544b1b0f8c53482b7f4f9e228cb25
sources: []
unpinned: 3
---

# docs/linux/advanced/lock_ddos.md

Aucune erreur trouvée. Tous les points vérifiables (source ou exécution) sont confirmés.

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/linux/advanced/lock_ddos.md:48 | "La base GeoIP legacy de `geoiplookup` n'est plus mise à jour", paquets `mmdb-bin`, sortie de `mmdblookup ... country iso_code` parsée avec `awk -F'"'` | Source missing: pas de clone local de libmaxminddb ni de doc MaxMind, non validé (la commande n'a pas pu être exécutée sans base GeoLite2, qui exige un compte). Plausible, non bloquant. |
| IMPRECISE | docs/linux/advanced/lock_ddos.md:81 | "<https://www.ipdeny.com/ipblocks/data/countries/cn.zone>" | Source tierce non pinnable: l'URL répond `HTTP/2 200` au 2026-11-29 (curl -I). |

## Vérifications par ligne (confirmées)

- L.33-36: `ss -tan` nécessaire pour voir SYN-RECV et TIME-WAIT. `misc/ss.c:251 @ origin/main`: `#define SS_CONN (SS_ALL & ~((1<<SS_LISTEN)|(1<<SS_CLOSE)|(1<<SS_TIME_WAIT)|(1<<SS_SYN_RECV)))`, utilisé quand `-a` est absent.
- L.33: le `sed 's/:[0-9]*$//'` donne `[2001:db8::1]` et `1.2.3.4` (testé).
- L.42/45: champs awk (`$6` UA, `$7` URL) corrects pour le format combined.
- L.84: `ipset restore` avec `create ... -exist` et `add ... -exist`, relançable (testé 2 fois, rc=0, 2 membres).
- L.101-114 et 116: config HAProxy valide (`haproxy -c`, 3.0.31), y compris `http-request track-sc0 req.hdr_ip(X-Forwarded-For,-1)`.
- L.120-128: `hdr_len` ne matche pas un header absent, `req.hdr_cnt` le fait: config valide.
- L.134: `ssl-min-ver` défaut TLSv1.2 depuis 2.2. `git show 50df1cb1e`: "The default value is "TLSv1.2"." (tag v2.2-dev9).
- L.140: `{ req.ver 1.0 }` accepté.
- L.162-176: `limit_req_status` et `limit_conn_status` distincts (`status_code` dans les 2 modules); test nginx 1.27: 6 requêtes passent (burst=5 + 1) puis 429. Défaut 503 de `limit_conn` non revérifié dans le source (valeur par défaut non lue, documentée).
- L.192-204 et 240-251: `php-fpm -t` (php 8.3) OK avec `;` en commentaire, pm static/dynamic.
- L.208-222: `map` avec `""`: curl avec `-A ""`, header vide, et `python-x` ferment la connexion (code 000, 444).
- L.226: `ngx_http_ssl_module.c`, commit ebd18ec1 "SSL: disabled TLSv1 and TLSv1.1 by default." présent à partir de release-1.27.3. Le `#ifndef SSL_OP_NO_TLSv1_2` dépend de la version OpenSSL, sans effet pratique.

## Freshness

Releases HAProxy et nginx depuis la date de l'article: rien touchant les claims (pas de "bientôt", "preview", date future dans le texte).

## Tests

- `haproxy -c -f h.cfg` (haproxy:3.0, 3 frontends dont variante X-Forwarded-For): rc=0.
- nginx 1.27: `nginx -t` OK, map UA vide / sans UA / python: connexion fermée; rate limit: 6x pass puis 429.
- `php-fpm -t -y` (php:8.3-fpm) avec les 2 pools: successful.
- `ipset restore` (alpine, NET_ADMIN) deux fois: rc=0.
- Pipeline `ss | sed` sur entrée IPv4/IPv6 factice: correct.
- `curl -I` ipdeny cn.zone: 200.
- Non testé: `mmdblookup` (pas de base GeoLite2), iptables réel.

Tally: claims=38 ERROR=0 OUTDATED=0 IMPRECISE=2
