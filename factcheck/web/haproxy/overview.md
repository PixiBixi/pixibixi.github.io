---
article: docs/web/haproxy/overview.md
checked: '2026-12-20'
commit: f856d53d3b91358242c3d47d510a74d7dae70aae
sources:
- repo: haproxy
  path: doc/configuration.txt
  lines: 9082-9140 (http-reuse), 3114-3123 (nbthread), 2293-2440 (cpu-policy), 3372-3392
    (ssl-default-bind-ciphersuites), 6508-6521 (balance uri), 7236-7286 (cookie),
    17408-17414 (crt dir), 32933-32975 (healthcheck section), dontlog-normal, dontlognull
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: doc/management.txt
  lines: 149-162 (-f)
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: doc/configuration.txt
  lines: no healthcheck section (grep empty)
  ref: v3.3.0
  commit: 7832fb21fe2dd11ce44e996d8e86802731b871b2
- repo: haproxy
  path: src/tcpcheck.c
  lines: 5204 (v3.4.0), 5145 (v3.2.0), 4928 (v3.0.0), 4869 (v2.4.0)
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: admin/systemd/haproxy.service.in
  lines: 7-12
  ref: origin/master
  commit: c2852d5b7c27fb93abc1cfb3246e6e172481ca17
- repo: haproxy
  path: CHANGELOG
  lines: 29856-29858 (2000/11/26 first write), commit a6cfa9098 (wrapper removed,
    v1.8-dev2)
  ref: origin/master
  commit: c2852d5b7c27fb93abc1cfb3246e6e172481ca17
- repo: haproxy
  path: doc/configuration.txt
  lines: 2370-2394 (chroot auto/opportunistic), 18846-18853 (bind http-hardening),
    35240-35300 (http-hardening profiles), 35412-35424 (delete-underscore-in-header-name),
    35435-35446 (delete-unregistered-header-fields)
  ref: v3.5.0
  commit: cf7df90c5e5f6e0629cfe1626be938c5739a8385
- repo: haproxy
  path: doc/management.txt
  lines: 268-270 (-dHharden)
  ref: v3.5.0
  commit: cf7df90c5e5f6e0629cfe1626be938c5739a8385
- repo: haproxy
  path: src/cfgparse-global.c
  lines: 166-195 (master-worker)
  ref: v3.5.0
  commit: cf7df90c5e5f6e0629cfe1626be938c5739a8385
- repo: haproxy
  path: src/tools.c
  lines: 3355-3371 (trusted networks), 3389-3420 (is_ip_untrusted)
  ref: v3.5.0
  commit: cf7df90c5e5f6e0629cfe1626be938c5739a8385
unpinned: 5
---

# docs/web/haproxy/overview.md

Article created 2026-02-21 (premier commit `git log --diff-filter=A`). Versions testees en conteneur: haproxy 3.4.7 et 3.2.26 (`docker run --rm haproxy:3.4`), 2.4 pour la comparaison.

Non sources (unpinned, 4): la liste des utilisateurs (Twitter, GitHub, Reddit, Airbnb), la mention "contributeur kernel", le contenu du configurateur Mozilla (le lien repond 200, le profil Intermediate n'a pas ete rejoue contre le depot mozilla), le chemin par defaut `/var/log/syslog` de rsyslog (depend de la distribution).

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/web/haproxy/overview.md:325 | "L'ancienne forme avec les `\r\n` échappés dans `option httpchk` fonctionne encore" | Faux depuis la 3.0: la forme est rejetee comme erreur fatale (HAProxy refuse de demarrer). En 2.4 c'etait un warning "deprecated". Run 3.4.7 et 3.2.26 avec `option httpchk GET /x HTTP/1.1\r\nHost:\ www.jdelgado.fr\r\nUser-Agent:\ haproxy_check` : `[ALERT] ... 'option httpchk' : hiding headers or body at the end of the version string is unsupported.Use 'http-check send' directive instead..`. Source: `src/tcpcheck.c:5204 @ v3.4.0` : `memprintf(errmsg, "hiding headers or body at the end of the version string is unsupported."` (le meme message etait "deprecated" en `src/tcpcheck.c:4869 @ v2.4.0`, "unsupported" des `v3.0.0:src/tcpcheck.c:4928`). |
| OUTDATED | docs/web/haproxy/overview.md:10 | "La dernière version stable est la **3.4**, la LTS en cours est la **3.2**." | La 3.4 est elle-meme une branche LTS (3.2 aussi, 3.4 va plus loin). `docker run --rm haproxy:3.4 haproxy -vv` : `Status: long-term supported branch - will stop receiving fixes around Q2 2031.` ; `haproxy:3.2` : `Status: long-term supported branch - will stop receiving fixes around Q2 2030.` La phrase laisse croire que 3.4 n'est pas LTS. |
| IMPRECISE | docs/web/haproxy/overview.md:126 | "sans la directive, HAProxy démarre autant de threads que de CPU auxquels le process est bindé" | Depuis la 3.3 la `cpu-policy` par defaut est `performance`, qui evince les coeurs "little" (CPU hybrides) : le nombre de threads peut etre inferieur au nombre de CPU. `doc/configuration.txt @ v3.4.0` : `"performance" being the default one` et `CPU clusters composed of cores whose performance is less than 80% of those of the next more performant one are evicted.` (commit b74336984 "switch to the "performance" cpu-policy by default", present des v3.3.0). Vrai tel quel sur des coeurs homogenes. |
| IMPRECISE | docs/web/haproxy/overview.md:127 | "`ssl-default-bind-ciphersuites` ... (directive distincte, obligatoire pour couvrir les deux versions)" | Non obligatoire : sans elle, les suites TLS 1.3 par defaut d'OpenSSL s'appliquent. Test 3.4.7 avec seulement `ssl-default-bind-ciphers` + `ssl-min-ver TLSv1.2` : `curl --tlsv1.3 --tls-max 1.3` repond 200. `doc/configuration.txt:3372 @ v3.4.0` : `The default TLSv1.3 ciphersuites of OpenSSL are: "TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_128_GCM_SHA256"`. La directive sert a restreindre/choisir, pas a "couvrir". |
| IMPRECISE | docs/web/haproxy/overview.md:232 | "Chaque fichier `.pem` doit contenir le certificat (fullchain) **et** la clé privée concaténés" | La cle peut etre dans un fichier voisin `<pem>.key`. Test 3.4.7 : `certs/solo.pem` (cert seul) + `certs/solo.pem.key` dans le repertoire `crt`, serveur sur SNI solo.test repond 200. `doc/configuration.txt:17399-17405 @ v3.4.0` : `If the file does not contain a private key, HAProxy will try to load the key at the same path suffixed by a ".key".` La recette de concatenation reste valable. |
| IMPRECISE | docs/web/haproxy/overview.md:125 | "`daemon` permet de lancer HAProxy en tant que daemon." | Ignore avec l'unit systemd presentee juste au-dessus (`-Ws`). `doc/configuration.txt:2478-2481 @ v3.4.0` : `This option is ignored in systemd mode.` Le snippet global de l'article est donc inoperant sous cette unit. |
| IMPRECISE | docs/web/haproxy/overview.md:293 | "Le client recevra un cookie dénommé srvid qui sera utilisé par haproxy pour balancer le traffic en round-robin." (et l.282 "effectuer un équilibrage de charge") | Le cookie sert a la persistance : un client avec cookie va sur le serveur designe, le round-robin ne s'applique qu'aux clients sans cookie. `doc/configuration.txt:7240 @ v3.4.0` : `Enable cookie-based persistence in a backend.` |
| IMPRECISE | docs/web/haproxy/overview.md:386 | "**balance uri whole** indique à haproxy de toujours envoyer le traffic pour une URI spécifique vers le même backend" | C'est le meme serveur du backend, et `whole` inclut la query string dans le hash. `doc/configuration.txt:6508-6514 @ v3.4.0` : `hashes either the left part of the URI (before the question mark) or the whole URI (if the "whole" parameter is present)` et `This ensures that the same URI will always be directed to the same server as long as no server goes up or down.` |
| IMPRECISE | docs/web/haproxy/overview.md:377 | "`option dontlog-normal` ... C'est souvent ce qu'on veut sur un frontend très chargé" | Le comportement decrit est exact (5xx, erreurs, timeouts, retries restent logues), mais upstream deconseille l'option et renvoie vers `log-separate-errors`. `doc/configuration.txt @ v3.4.0` (option dontlog-normal) : `It is strongly discouraged to use this option as most of the time, the key to complex issues is in the normal logs which will not be logged here. If you need to separate logs, see the "log-separate-errors" option instead.` |
| IMPRECISE | docs/web/haproxy/overview.md:21 | "Il est également utilisé par de nombreux sites populaires : Twitter, GitHub, Reddit, Airbnb" | Source missing: aucune liste d'utilisateurs dans le depot (`git ls-tree` sans users/adopters, `doc/intro.txt` ne cite pas ces sites). Non valide, a sourcer ou retirer ("Twitter" est devenu X). |

## Tests

Tous les runs en conteneurs jetables (`docker run --rm`), configs dans le scratchpad.

- `haproxy -c -f conf.d/` (3.4.7) avec les snippets global + defaults + frontends : valide, un fichier `README.txt` dans le repertoire est ignore (seuls les `.cfg` sont charges, conforme a l'article). Les warnings viennent de mon ordre `http-request` apres `use_backend`, pas de l'article.
- Frontend sans `default_backend` (bind 8081, host non matche) : HTTP 503. Confirme l.225.
- `http-request redirect scheme https` sans `code` : 302 ; avec `code 301` : 301. Confirme l.409-414.
- Healthcheck 3.4: config `healthcheck` + `server ... check healthcheck check_v1` valide en 3.4.7, rejetee en 3.2.26 (`unknown keyword 'healthcheck'`). Pas de section dans `doc/configuration.txt @ v3.3.0`. Run avec 3 serveurs: server1 recoit `GET /health` avec `Host: www.jdelgado.fr` (le check de section remplace le `HEAD /` du backend), server3 sans `healthcheck` recoit `HEAD /`. Confirme l.327-347.
- Terminaison TLS: certificat concatene dans `certs/`, `alpn h2,http/1.1` : `curl --http2` renvoie 200 en HTTP/2 ; redirection 301 sur le port clair ; fichier `.hidden` ignore ; ACL `hdr(host)` suffit en TLS/h2. Confirme l.229-261.
- Redirection par map (`map_str` sur `path`) : `/uri1.html` -> 301 `https://monsite.fr/coucou`, la query string `?a=1` ne change pas la cle, host non matche -> pas de redirection. Confirme l.427.
- Snippets backend (cookie srvid, httpchk HEAD /, backup, `balance uri whole` + `hash-type consistent`, `timeout check 3000`, `compression`, `option dontlog-normal`) : parse OK en 3.4.7 (seul echec: resolution DNS de `varnish01.vlan`, attendu, passe avec `-dr`).
- Unit systemd: `admin/systemd/haproxy.service.in @ origin/master` correspond a l'article (Environment, ExecStart, ExecReload). Unit Debian (paquet `haproxy_3.0.11-1+deb13u5` extrait dans `debian:stable-slim`) : `ExecStart=/usr/sbin/haproxy -Ws -f $CONFIG -p $PIDFILE $EXTRAOPTS`, pas de `$CFGDIR`. Confirme l.84. `haproxy-systemd-wrapper` supprime par `a6cfa9098` (v1.8-dev2). Confirme l.75.
- Creation en 2000 : `CHANGELOG:29856-29858` `2000/11/26 : first write`. Confirme l.12-13.
- `-f <cfgdir>` : texte cite l.56-69 identique a `doc/management.txt:149-162 @ v3.4.0`.
- `http-reuse safe` est bien le defaut (`doc/configuration.txt:9125 @ v3.4.0` : `"safe"   : this is the default and the recommended strategy.`). Confirme l.181.
- `option httpchk` legacy `\r\n` : echec fatal en 3.4.7 et 3.2.26, warning en 2.4 (voir ERROR).
- URLs `docs.haproxy.org/3.4/management.html` et configurateur Mozilla (`version=3.4`) : HTTP 200.
- Freshness: releases depuis la creation de l'article (3.4.0 publiee, 3.5-dev14 au 2026/11/25). Seul changement touchant une affirmation: cpu-policy `performance` par defaut depuis 3.3 (voir IMPRECISE l.126).

Tally: claims=45 ERROR=1 OUTDATED=1 IMPRECISE=8

## Passe 2026-12-20 : ajouts HAProxy 3.5 (commit f23befb3)

Seules les lignes ajoutées par `f23befb3` ont été vérifiées, contre `v3.5.0` et un conteneur `haproxy:3.5` (3.5.1).

Non sourcé (unpinned, +1) : `chroot /var/lib/haproxy` dans le package Debian et le `dev/log` créé par rsyslog (l.135, pas rejoué).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE (corrigé) | docs/web/haproxy/overview.md:221 | "`basic-web` est le plus strict des 3 profils fournis" et l'exemple `bind *:80 http-hardening basic-web`, sans autre avertissement | Exact, mais `basic-web` supprime aussi tous les headers `x-*` du client et tous les trailers, et rejette les méthodes avancées. `doc/configuration.txt:35285 @ v3.5.0` : `delete-unregistered-header-fields    on` (`off` dans `untrusted`), et `doc/configuration.txt:35435-35446 @ v3.5.0` : `Deletes from requests and responses any header field whose name starts with 'x-'`. Encadré ajouté l.223, validé par un test (voir plus bas). |
| IMPRECISE (corrigé) | docs/web/haproxy/overview.md:227 | "une connexion qui vient d'une adresse non locale prend `untrusted`" | Ici, "local" inclut RFC1918, link-local et ULA IPv6. `src/tools.c:3355-3371 @ v3.5.0` (`10.0.0.0/8 private (RFC1918)`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7 unique local`). Derrière un LB en IP privée sans PROXY protocol, tout passe en `trusted`, donc sans contrôle. Confirmé par test : client `192.168.215.1` sans profil, rien n'est filtré. |
| IMPRECISE (corrigé) | docs/web/haproxy/overview.md:87 | "Seule la variante `master-worker no-exit-on-failure` reste acceptée." | Seulement si le process est lancé avec `-W` ou `-Ws`. `src/cfgparse-global.c:182-184 @ v3.5.0` : `'%s %s' is only supported in master-worker mode. Use -W or -Ws in the startup script.` |

### Vérifié, sans écart

- Message de suppression de `master-worker` : texte identique à `src/cfgparse-global.c:178 @ v3.5.0`.
- `chroot opportunistic` appliqué automatiquement en root sans directive, `chroot /` pour revenir en arrière : `doc/configuration.txt:2370-2394 @ v3.5.0`.
- `haproxy -dHharden` : `doc/management.txt:268-270 @ v3.5.0`.
- `bind` sans profil : `untrusted` pour une source non locale, sinon `trusted` : `doc/configuration.txt:18846-18853 @ v3.5.0`.
- `trusted` est "all off", et `untrusted` supprime les headers qui contiennent un `_` (`delete-underscore-in-header-name on`) : `doc/configuration.txt:35240-35300 @ v3.5.0`.

### Tests

- `haproxy:3.5` (3.5.1-22fed85). Front `bind :8080 http-hardening basic-web` avec `option forwardfor` et `http-request set-header X-Added-By-Haproxy yes`, puis un écho de `%[req.hdrs]`. Requête curl avec `X-Request-ID`, `X-Forwarded-For: 203.0.113.7`, `X_Legacy` et `Custom-Header`. Côté backend : `x-request-id`, le `x-forwarded-for` du client et `x_legacy` sont supprimés ; `custom-header`, `x-added-by-haproxy` et le `x-forwarded-for` ajouté par HAProxy sont gardés.
- Même front sans profil (`bind :8082`), client `192.168.215.1` : tous les headers sont gardés (`trusted`).

Tally (passe 2026-12-20) : claims=9 ERROR=0 OUTDATED=0 IMPRECISE=3 (3 corrigés)
