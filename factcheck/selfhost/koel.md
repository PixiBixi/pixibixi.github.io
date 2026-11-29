---
article: docs/selfhost/koel.md
checked: '2026-11-29'
commit: 31397898649cbb76d9130283454c8e2764696c07
sources:
- repo: koel
  path: package.json
  lines: 103-106
  ref: v10.0.0
  commit: 1cd9caa89911ddf6d781d5bed38111158c590b45
unpinned: 4
---

# docs/selfhost/koel.md

Note : `git fetch` a echoue (hors ligne), les clones locaux sont lus tels quels (tag v10.0.0 du 2026-11-29 deja present localement).

| Severity | Line | Article | Actual |
|---|---|---|---|
| IMPRECISE | docs/selfhost/koel.md:25 | "Sans ce fichier persistant, une recréation du conteneur génère une nouvelle clé et tout ce qui est chiffré devient illisible" | Sans `.env` monté, l'entrypoint ne génère aucune clé : `koel-init` saute tout (pas de migration, pas de `koel:init`) et le conteneur démarre Apache sans configuration (rc=0, testé). Le risque de clé régénérée n'existe que si le `.env` est créé dans le conteneur (ex. `koel:init` en `exec`). Le conseil (monter un `.env`) reste bon. `koel-init` : `echo "No .env file found in /var/www/html. Make sure to mount a .env file to store the configuration."` puis `exit 0` (koel/docker `koel-init` @ origin/HEAD) |
| IMPRECISE | docs/selfhost/koel.md:86 | "À chaque démarrage, le conteneur lance `koel:init`" | Vrai seulement avec un `.env` monté et `SKIP_INIT` non défini. `koel-init` : `if [[ -z "${SKIP_INIT}" ]]; then ... php artisan koel:init --no-assets --no-interaction` (koel/docker `koel-init` @ origin/HEAD). Sans `.env` : voir ligne 25. Observation : l'init prend ~2 min au premier démarrage (migrations), Apache n'écoute qu'après, le `curl` renvoie 000 d'ici là |
| IMPRECISE | docs/selfhost/koel.md:21 | "une release par mois environ" | ~29 tags entre v9.3.3 (2026-05-17) et v9.15.0 (2026-09-28), soit environ 1 par semaine (5 en septembre : v9.11.2, v9.11.3, v9.12.0, v9.13.0, v9.14.0, v9.14.1, v9.15.0). `git tag --sort=creatordate` dans koel/koel |
| IMPRECISE | docs/selfhost/koel.md:94 | "Node, qui demanderait une version 22.18+ absente de Debian 13 (20.19)" | Faux pour la version épinglée : v9.15.0 déclare `"node": "^20.19.0 \|\| >=22.12.0"` (`package.json:85-87 @ v9.15.0`), et Debian 13 fournit `nodejs 20.19.2` (testé : `apt-cache policy nodejs` sous debian:13). C'est vrai depuis v10.0.0 (publiée aujourd'hui) : `"node": "^22.18.0 \|\| ^24.11.0 \|\| >=26.0.0"` (`package.json:103-105 @ v10.0.0`). La phrase ne se date pas : à reformuler "depuis Koel 10". Le choix de l'archive reste justifié |
| IMPRECISE | docs/selfhost/koel.md:101 | "MySQL 8+ ou MariaDB 10.6+" | Source missing : la doc amont dit seulement `Koel has been tested with MySQL, MariaDB, PostgreSQL, and SQLite.` (`docs/guide/getting-started.md:17 @ v9.15.0`), la CI teste MariaDB 11.7 (`.github/workflows/test-backend-mariadb.yml:31`). Les bornes 8 et 10.6 ne sont dans aucun fichier lu |
| IMPRECISE | docs/selfhost/koel.md:107 | `apt install php8.4-fpm ... mariadb-server ffmpeg` puis `sudo -u www-data php artisan koel:init --no-assets` (installe le scheduler dans la crontab de `www-data`, l.131-135) | La liste apt n'inclut pas `cron` : `crontab` est absent d'une `debian:13` de base (`which crontab` vide, testé). `tryInstallingScheduler` échoue alors avec `Failed to install scheduler. Please install manually` et le re-scan quotidien (l.196) n'existe pas. Ajouter `cron` au `apt install`. Au passage, `mariadb-server` sur Debian 13 = 11.8 |

## Claims valides (vérifiés, rien à corriger)

- `phanan/koel:9.15.0` existe (pull OK) ; volumes `/music`, `/var/www/html/storage/app/public/images`, `/var/www/html/storage/search-indexes` : `VOLUME ["/music", "/var/www/html/storage/app/public/images", "/var/www/html/storage/search-indexes"]` (`Dockerfile @ origin/HEAD`)
- `.env` vide monté : `koel:init` y écrit `APP_KEY` (testé : `APP_KEY="base64:..."` écrit dans le fichier hôte)
- Identifiants `admin@koel.dev` / `KoelIsCool` : `User.php:105-106 @ v9.15.0` ; `koel:admin:change-password` existe (`app/Console/Commands/Admin/ChangePasswordCommand.php`, testé `--help`)
- `FORCE_HTTPS` : `'force_https' => env('FORCE_HTTPS', false)` (`config/koel.php:213`)
- Docker : pas de démon cron (`ps` : seulement apache2), mais la crontab `www-data` est bien écrite (`* * * * * cd /var/www/html && php artisan schedule:run`) : l'affirmation "le scan quotidien ne tourne pas tout seul" est vraie. `cron` est pourtant installé dans l'image mais jamais lancé (`Dockerfile`, `koel-entrypoint`)
- `docker compose exec -T --user www-data koel php artisan koel:scan` fonctionne (testé, `Scanning completed!`)
- Archive : `koel-v<version>.tar.gz`, contient `vendor/` (`composer install --no-dev`) et le front compilé (`koel:init --no-interaction`), `.env` supprimé, `.env.example` conservé, dossier racine `koel/` (`release.yml @ v9.15.0`)
- `--no-assets` : option de `koel:init` ; `TRANSCODE_FLAC=false` dans `.env.example:225`, `TRANSCODE_BIT_RATE=128` par défaut (le 256 de l'article est un choix) ; `FFMPEG_PATH` auto-détecté si vide (FFmpeg bien optionnel) ; media path stocké en base via `Setting::set('media_path', ...)` ; `MEDIA_PATH=/music` fixé par l'image
- PHP >= 8.3 (`composer.json:12`), extensions exif/gd requises ; Debian 13 : `php8.4-{bcmath,curl,gd,mbstring,mysql,xml,zip}` existent, `exif` est dans `php8.4-common`
- Freshness : v10.0.0 publié le 2026-11-29, l'image `latest` (Dockerfile) cible déjà `KOEL_VERSION_REF=v10.0.0` ; le `tested_with: Koel 9.15` et la variable `koel_version: 9.15.0` ne sont plus la dernière version

## Tests

- `docker compose` de l'article (image `phanan/koel:9.15.0`, `mysql:8.4`, healthcheck `mysqladmin ping -h localhost`, port remappé en 18099) : démarre ; init terminée en ~2 min (migrations), admin créé, crontab `www-data` écrite, HTTP 200 sur `/`, `koel:scan` OK, media_path=/music. Pas de race DB observée avec le healthcheck.
- `koel-init` sans `.env` monté : message "No .env file found", rc=0, rien d'initialisé.
- `debian:13` : `crontab` absent ; `nodejs` 20.19.2 ; `php8.4-fpm` 8.4.28 ; `mariadb-server` 11.8.9.
- Non testés : la procédure manuelle complète (nginx, tarball sur hôte), la config nginx, le bloc `.env` ini.

Tally: claims=27 ERROR=0 OUTDATED=0 IMPRECISE=6
