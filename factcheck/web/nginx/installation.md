---
article: docs/web/nginx/installation.md
checked: '2026-11-29'
commit: 16bb70508015ca44aa72bc6e68d1faeb192dba34
sources:
- repo: nginx
  path: src/event/ngx_event_openssl.h
  lines: 214-216
  ref: origin/stable-1.30
  commit: 07c14df1341e261a400b37970eca8cfa275854c0
- repo: nginx
  path: src/http/modules/ngx_http_gzip_filter_module.c
  lines: 103-105, 1104-1113
  ref: origin/stable-1.30
  commit: 07c14df1341e261a400b37970eca8cfa275854c0
- repo: nginx
  path: auto/options
  lines: 224-226
  ref: origin/stable-1.30
  commit: 07c14df1341e261a400b37970eca8cfa275854c0
- repo: nginx
  path: docs/xml/nginx/changes.xml
  lines: 2440-2488 (1.27.3)
  ref: origin/master
  commit: e76b6746c92d8b1167f361977032d123f8f92393
unpinned: 8
---

# docs/web/nginx/installation.md

Article cree le 2026-02-21. Une grande partie des affirmations a ete verifiee par execution dans un conteneur `debian:trixie` (arm64) avec le depot nginx.org, plus lecture du source nginx et php-src.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/web/nginx/installation.md:270 | "`json` est intégré au cœur depuis PHP 8.0, `mcrypt` a été retiré en 7.2 et `xmlrpc` en 8.0, `geoip` n'est pas packagé dans Debian trixie. Les demander fait échouer tout l'`apt-get`." | Seul `php-geoip` fait échouer l'apt (`E: Unable to locate package php-geoip`). `php-json` s'installe sans erreur (paquet de transition, `Depends: php-common, php8.4-json`, aucune ligne `Inst php8.4-json`), et `php-mcrypt` et `php-xmlrpc` s'installent aussi: Debian trixie les package depuis PECL (`Inst php8.4-mcrypt (3:1.0.7-5 ...)`, `Inst php8.4-xmlrpc (3:1.0.0~rc3-10 ...)`). Le retrait du cœur est exact (`php-src PHP-7.2:UPGRADING:294-295`: "The deprecated mcrypt extension has been moved to PECL."), mais la conséquence annoncée est fausse pour 3 des 4 modules. |
| ERROR | docs/web/nginx/installation.md:64 | "Les paquets `nginx-extras` et `nginx-doc` sont des paquets Debian : ils ne sont pas dans ce dépôt et entrent en conflit avec le nginx de nginx.org." | Vrai pour `nginx-extras` (`nginx-extras Depends nginx (= 1.26.3-3+deb13u11)` donc `E: Unable to correct problems` avec le pin 900). Faux pour `nginx-doc`: `apt-get install -y nginx nginx-doc` avec nginx.org installe sans erreur (`Setting up nginx (1.30.8-1~trixie)`, `Setting up nginx-doc (1.26.3-3+deb13u11)`), `nginx-doc` n'a aucune dépendance sur `nginx`. Un lecteur croit à une incompatibilité qui n'existe pas. |
| IMPRECISE | docs/web/nginx/installation.md:55 | "Candidat : 1.30.6-1~trixie" | Le candidat réel est `Candidate: 1.30.8-1~trixie` (`apt-cache policy nginx` dans trixie + nginx.org, 2026-11-29). Exemple de sortie périmé, le texte dit seulement "finit par `~trixie`", ce qui reste vrai. |
| IMPRECISE | docs/web/nginx/installation.md:314 | "Candidat : 1:11.8.6-0+deb13u1" | Le candidat réel est `Candidate: 1:11.8.9+ds-0+deb13u1`. Même remarque: exemple de sortie périmé, la branche 11.8 est correcte. |
| IMPRECISE | docs/web/nginx/installation.md:286 | "Pour WordPress avec beaucoup de plugins, voici des valeurs larges : `opcache.memory_consumption=128`" | `php -i` sur php8.4-fpm de trixie: `opcache.memory_consumption => 128 => 128`, `opcache.interned_strings_buffer => 8`, `opcache.max_accelerated_files => 10000`. 128 est la valeur par défaut, seuls 16 et 100000 sont relevés. Le lecteur peut croire avoir augmenté la mémoire OPcache alors que non. |
| IMPRECISE | docs/web/nginx/installation.md:196 | `/etc/nginx/snippets/ssl.conf`, `protect.conf`, `letsencrypt.conf` | Le paquet nginx.org ne crée pas `/etc/nginx/snippets` (`ls /etc/nginx` après install: `conf.d fastcgi_params mime.types modules nginx.conf scgi_params uwsgi_params`), ni `/etc/nginx/ssl`. Le répertoire existe avec le paquet Debian. Un `mkdir -p /etc/nginx/snippets /etc/nginx/ssl` manque pour qui suit l'article avec le dépôt nginx.org. |

## Claims verifiees sans ecart

- Debian trixie: nginx 1.26 (`1.26.3-3+deb13u11`), PHP 8.4 (`8.4.28`), MariaDB 11.8, `php8.4-opcache` tiré par `php8.4-fpm` (`Depends ... php8.4-opcache`).
- nginx.org: stable 1.30 (`release-1.30.8`), mainline 1.31 (`release-1.31.10`), URL `packages/mainline/debian` valide, clé GPG et ligne `deb [signed-by=...] ... trixie nginx` fonctionnelles, pin 900 fait préférer nginx.org.
- Modules nginx.org: `nginx-module-acme`, `geoip`, `image-filter`, `njs`, `otel`, `perl`, `xslt` existent.
- `user nginx` par défaut dans le paquet nginx.org, pas de `sites-enabled`/`modules-enabled`, `include conf.d/*.conf`; `www-data` propriétaire du socket PHP-FPM (`listen.owner = www-data` dans `www.conf`, socket `/run/php/php8.4-fpm.sock`).
- `ssl_protocols` par défaut `TLSv1.2 TLSv1.3` depuis 1.27.3: `docs/xml/nginx/changes.xml` `<changes ver="1.27.3" date="2024-11-26">` "now TLSv1 and TLSv1.1 protocols are disabled by default." (`NGX_SSL_DEFAULT_PROTOCOLS (NGX_SSL_TLSv1_2|NGX_SSL_TLSv1_3)`, `ngx_event_openssl.h:214`).
- `--with-ipv6` déprécié: `auto/options:224-226` `warning: the \"--with-ipv6\" option is deprecated`; `nginx -V` n'en contient aucun.
- `gzip_min_length` 20 (`ngx_conf_merge_value(conf->min_length, prev->min_length, 20)`), `gzip_comp_level` bornes 1 à 9, `text/html` toujours compressé (défaut de `gzip_types` = `ngx_http_html_default_types`).
- `ignore_invalid_headers` à `on` par défaut (`ngx_conf_merge_value(conf->ignore_invalid_headers, prev->ignore_invalid_headers, 1)`), ligne ignorée avec log `NGX_LOG_INFO` puis `continue` (`ngx_http_request.c:1484-1492`).
- `nginx -t` échoue sur `unknown directive "more_set_headers"` avec nginx.org; `gzip on` déclaré dans `nginx.conf` + `conf.d/gzip.conf` donne `"gzip" directive is duplicate in /etc/nginx/conf.d/gzip.conf:1`.
- Config complète de l'article: `nginx -t` OK; `.env` 403, `a.conf` 403, `/.well-known/acme-challenge/tok` 200 (la location `^~` coupe bien l'évaluation des regex); réponse gzip avec `Vary: Accept-Encoding` et HSTS.
- OPcache: `fast_shutdown` supprimé en 7.2 (`UPGRADING:371-372`), `max_file_uploads` 20, `expose_php` On par défaut, valeurs en Mo.
- MariaDB: `mariadb-secure-installation` présent dans `mariadb-client`, `mysql_secure_installation` n'existe plus que via `mariadb-client-compat` (lien `mysql_secure_installation -> mariadb-secure-installation`).

## Non sourcé (non validé, non compté en IMPRECISE)

- Liste ciphers, `ssl_session_timeout 1d`, `ssl_session_tickets off`, HSTS `max-age=63072000` "Mozilla Intermediate": ssl-config.mozilla.org non relu dans cette passe, source missing.
- "1 Mo de cache ~4000 sessions": commentaire repris de la doc nginx, non relu dans le source.
- "`X-XSS-Protection` ... pouvait même introduire des failles", "TLS 1.0/1.1 interdits RFC 8996": connaissance générale, non revérifiés.
- "Le dépôt nginx.org ne fournit que `nginx` et des modules dynamiques": `apt-cache search` montre aussi `nginx-nr-agent` et `nginx-snippets` dont l'origine (nginx.org ou Debian) n'a pas été tranchée.
- Freshness: la version 1.30.8 / 1.31.10 est postérieure aux exemples; aucune annonce "bientôt/prévu" dans l'article.

## Tests

- `docker run debian:trixie`: ajout du dépôt nginx.org (stable puis mainline) avec les commandes exactes de l'article: OK, candidat `1.30.8-1~trixie`.
- Install `nginx` + `nginx-doc`: OK. `apt-get install -s nginx-extras`: échec de résolution (conflit).
- `apt-get install -s` de la liste PHP de l'article: OK, `php8.4-opcache` tiré. `php-geoip`: introuvable. `php-json`, `php-mcrypt`, `php-xmlrpc`: s'installent.
- `php -i` défauts OPcache et `max_file_uploads`.
- `nginx -t` + runtime (curl) sur la config complète de l'article; variantes `more_set_headers` et `gzip` dupliqué.
- Lecture source nginx (`stable-1.30`, `master`) et php-src (`PHP-7.2` UPGRADING, `master`).

Tally: claims=48 ERROR=2 OUTDATED=0 IMPRECISE=4
