---
article: docs/selfhost/nextcloud.md
checked: '2026-11-29'
commit: b7bfadea54f69de902191e1217bf4d1842fe7c78
sources: []
unpinned: 11
---

# docs/selfhost/nextcloud.md

Article daté du 2026-11-04 (dernier commit), créé avant. 30 claims extraits, 1 ERROR, 3 IMPRECISE. Unpinned : `app:install onlyoffice` (id de l'app du store, non vérifié, pas de réseau vers apps.nextcloud.com).

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/selfhost/nextcloud.md:245-251 | "Côté nginx, dans votre nginx.conf : `client_max_body_size 17G;` ... Vous pouvez désormais upload des fichiers jusqu'à 16G" | Le vhost de l'étape 5 (config officielle, dont l'article dit de partir) pose la directive dans le bloc `server`, qui l'emporte sur une valeur mise au niveau `http` de `nginx.conf`. Un upload non chunké dépasse alors 512M et reçoit un 413. Il faut modifier la directive dans le vhost. Testé : `http { client_max_body_size 17G; }` + `server { client_max_body_size 512M; }`, POST de 600 MB, résultat `413`. Source : `admin_manual/installation/nginx-root.conf.sample:58 @ a38b5552` : `client_max_body_size 512M;` |
| IMPRECISE | docs/selfhost/nextcloud.md:236, 251 | "Par défaut, vous ne pourrez pas upload de gros fichiers" / "jusqu'à 16G" | La limite par défaut est 512 MB, et `upload_max_filesize`/`post_max_size` ne s'appliquent pas aux uploads chunkés ni aux PUT WebDAV simples, où les timeouts PHP et web server limitent. Le client de synchro n'est pas concerné (chunks). Source : `big_file_upload_configuration.rst:4` : "The default maximum file size for uploads is 512MB." et "The ``upload_max_filesize`` and ``post_max_size`` settings may not apply to file uploads through WebDAV single file PUT requests or `Chunked file uploads". Pour 16G il faut aussi`max_execution_time`/`max_input_time`,`fastcgi_read_timeout` et un espace temp suffisant. |
| IMPRECISE | docs/selfhost/nextcloud.md:121-130 | Service systemd `nextcloudcron.service` avec seulement `User` et `ExecStart` | La doc officielle ajoute `KillMode=process` ("necessary for external programs that are started by the cron job to keep running after the cron job has finished") et `ExecCondition=php -f /var/www/nextcloud/occ status -e` (saute le run si l'instance est en maintenance/KO). Le reste (timer, absence de `[Install]` dans le service) est conforme. Source : `background_jobs_configuration.rst:131-140 @ a38b5552`. |
| IMPRECISE | docs/selfhost/nextcloud.md:225-232 | Community Document Server présenté sans contrainte de plateforme | L'app ne tourne que sur x86-64 Linux glibc. Source : `documentserver_community/README.md @ 39dbbbe7` : "The community document server only supports running on x86-64 Linux servers using glibc based distributions." Un lecteur sur ARM (Raspberry Pi) ou Alpine fera l'install sans pouvoir l'utiliser. |

## Claims vérifiés sans écart

- :14 dernière stable 35, PHP 8.3 à 8.5 : `lib/versioncheck.php:9,17 @ stable35` `PHP_VERSION_ID < 80300` et `>= 80600`; tag `v35.0.3` du 2026-11-12, `version.php` `35.0.3`. 36 est `dev` sur master.
- :18 Debian 13 / PHP 8.4 : conteneur `debian:13`, `PHP 8.4.28`; `redis-server 5:8.0.2-3+deb13u3`.
- :28-35 `latest.zip` + `latest.zip.sha256`, `--ignore-missing` : le `.sha256` contient 2 lignes (`latest.zip` et `latest.metadata`), donc `--ignore-missing` est nécessaire. Zip des tags GitHub sans `3rdparty` non vérifié contre GitHub (sous-module), cohérent avec le dépôt.
- :72 `occ _completion --generate-hook` : `lib/private/Console/Application.php:141,146,176` exclut `_completion` des checks; doc `occ_command.rst` identique.
- :84 `default_phone_region` : option présente (`config.sample.php:260`), set testé sur NC 35.0.3.
- :94 `skeletondirectory ""` : `config.sample.php:304-306` "Set empty string to not copy any skeleton files". Testé sur NC 35.0.3 : utilisateur créé avec `skeletondirectory=""`, PROPFIND ne renvoie que la racine (contrôle sans option : Documents, Photos, Templates, PDFs...). Upstream recommande en plus `templatedirectory=""` pour supprimer le dossier Templates; non observé en test.
- :104 `files_external` et :168 `encryption` livrées désactivées : présentes dans `shippedApps`, absentes de `defaultEnabled` (`core/shipped.json:14,19,61-110`); `app:enable` testé OK.
- :170-173 `encrypt-all` et maintenance : `EncryptAll.php:83-84` `This command cannot be run with maintenance mode enabled.`, `forceMaintenanceAndTrashbin()` l.97 et `resetMaintenanceAndTrashbin()` l.103/107. Reproduit : message exact obtenu avec `maintenance:mode --on`.
- :110 `app:update --all` : testé, `All apps are up-to-date or no updates could be found`.
- :158 `background:cron` : testé, `Set mode for background jobs to 'cron'`.
- :132-147 timer : `OnBootSec=5min`, `OnUnitActiveSec=5min` identiques à la doc officielle.
- :179 APCu local, Redis distribué/locks : `caching_configuration.rst:113-114` "APCu is faster for local caching than Redis. If you have enough memory, use APCu for Memory Caching and Redis for File Locking."
- :193-195 sed Redis sur le `redis.conf` Debian 13 : `port 6379`, `# unixsocket ...`, `# unixsocketperm 700` bien réécrits; `redis-server` démarre, socket `srwxrwx--- redis redis`, `www-data` (groupe `redis`) fait `connect()` + `ping()` en PHP : `bool(true)`.
- :204 APCu en CLI : `apc.enable_cli=0` (testé), `Memcache/APCu.php:128` `isAvailable()` faux en CLI, `Factory.php:72-76` "CLI should not fail if APCu is not available but fallback to NullCache."
- :206 file locking actif par défaut : `Server.php:870` `getSystemValueBool('filelocking.enabled', true)`; sans `memcache.locking` fallback `DBLockingProvider` (l.878).
- :210-218 clés `redis.host/port/timeout`, `memcache.*` : testé avec `--type=integer` et `--type=double`, `config.php` donne `'port' => 0`, `'timeout' => 0.0`.
- :221 `redis.session.*` sans lien avec le file locking : cohérent (le locking passe par `memcache.locking`, `Server.php:866-885`).
- :228-232 `documentserver_community` : autoconfiguration si "Document Editing Service address" vide, URL manuelle `https://<nextcloud_server>/apps/documentserver_community/`, pas de support commercial, pour usage domestique : README identique; `info.xml` `max-version="35"`.
- :238-243 `php_value nom valeur` refusé, `php_value[nom] = valeur` accepté : testé avec `php-fpm8.4 -t` sur Debian 13 (`ERROR: failed to load configuration file` pour la syntaxe Apache, `test is successful` pour la syntaxe crochets). Chemin `/etc/php/8.4/fpm/pool.d/www.conf` existe.
- `.user.ini` de stable35 ne fixe plus `upload_max_filesize` (commit `c6a69ba925` "Remove the upload and memory setting"), donc pas de surcharge du pool FPM.

## Tests

- `docker run nextcloud:35-fpm` puis `nextcloud:35-apache` (SQLite, NC 35.0.3, PHP 8.5.13) : `app:list --shipped`, `config:system:set` (phone region, skeleton, redis host/port/timeout, memcache.*), `app:enable files_external|encryption`, `encryption:enable`, `encryption:encrypt-all` avec maintenance active, `background:cron`, `app:update --all`, création d'utilisateurs avec/sans skeleton + PROPFIND WebDAV. Tout conforme.
- `docker run debian:13` : `apt install php-fpm php-apcu php-redis redis-server nginx`, `php-fpm8.4 -t` (2 syntaxes), `sed` Redis + connexion socket depuis `www-data`, `apc.enable_cli`. Conforme.
- `docker run debian:13` + nginx : `client_max_body_size 17G` (http) et `512M` (server), POST 600 MB : `413`. Confirme l'ERROR.
- Non testé : MariaDB `CREATE USER ... GRANT` (syntaxe standard), `systemctl` (pas de systemd dans le conteneur), `app:install onlyoffice` (accès store).
- Freshness : tags upstream depuis 2026-11-04, aucun `v35.x` postérieur à `v35.0.3` (2026-11-12) ne touche une claim; le blocs YAML/JSON sont couverts par le hook.

Tally: claims=30 ERROR=1 OUTDATED=0 IMPRECISE=3
