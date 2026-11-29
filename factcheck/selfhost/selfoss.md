---
article: docs/selfhost/selfoss.md
checked: '2026-11-29'
commit: d67464f8add42dbdf5921bb92ee2fe231b5becdb
sources:
- repo: selfoss
  path: .nginx.conf
  lines: 1-14
  ref: origin/master
  commit: daa16d97f0f0391fa8c7d2b08832005ac13535c0
- repo: selfoss
  path: src/helpers/Configuration.php
  lines: 40-135
  ref: origin/master
  commit: daa16d97f0f0391fa8c7d2b08832005ac13535c0
- repo: selfoss
  path: docs/content/docs/administration/options.md
  lines: 1-280
  ref: origin/master
  commit: daa16d97f0f0391fa8c7d2b08832005ac13535c0
- repo: selfoss
  path: NEWS.md
  lines: 1-40
  ref: origin/master
  commit: daa16d97f0f0391fa8c7d2b08832005ac13535c0
- repo: selfoss
  path: src/daos/mysql/Database.php
  lines: 60-230
  ref: origin/master
  commit: daa16d97f0f0391fa8c7d2b08832005ac13535c0
- repo: selfoss
  path: docs/content/docs/administration/requirements.md
  lines: '9'
  ref: origin/master
  commit: daa16d97f0f0391fa8c7d2b08832005ac13535c0
unpinned: 2
---

# docs/selfhost/selfoss.md

Date de l'article : réécriture récente (release 2.19 d'octobre 2022, build de dev 2.20-3f56000 du 2026-10-31, présent dans origin/master).

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/selfhost/selfoss.md:81 | `location ~* \.(gif\|jpg\|png)$ { expires 30d; }` placé avant les locations `favicons\|thumbnails` et `/`, présenté comme repris du `.nginx.conf` livré (l. 46) | Cette regex corrigée capte en premier (nginx prend la première regex qui matche) `/favicons/*.png`, `/thumbnails/*.jpg` et les images de `public/` : le `try_files` de repli vers `/data/` ou `/public/` n'est jamais appliqué, donc 404. Testé dans nginx:alpine avec l'article tel quel : `/favicons/a.png 404`, `/bg.gif 404`. Avec la regex upstream `~* \ (gif\|jpg\|png)` (qui ne matche qu'un espace littéral, donc jamais) : 200 et 200. Upstream, `.nginx.conf:4-6 @ origin/master daa16d9` : `location ~* \ (gif\|jpg\|png) {` / `expires 30d;`. Il faut remonter le bloc favicons/thumbnails avant, ou mettre le `expires` dans les blocs de repli, ou retirer la regex. |
| IMPRECISE | docs/selfhost/selfoss.md:46 | « Les règles `location` reprennent le `.nginx.conf` livré avec selfoss » | Le bloc diffère : regex images modifiée (voir ci-dessus) et ajout de `\|\.ht` dans le deny. Upstream : `location ~* ^/(data\/logs\|data\/sqlite\|config\.ini) {` (`.nginx.conf:8 @ origin/master`). |
| IMPRECISE | docs/selfhost/selfoss.md:31 | « le lien `latest` de Cloudsmith pointe sur un vieux build » | Non vérifié (source missing) : l'API Cloudsmith n'a pas pu être interrogée, seule l'URL du build `2.20-3f56000` a été confirmée (HTTP 200, `application/zip`, 7044788 octets). |

## Claims vérifiés sans écart

- 2.19 dernière release stable, 2022 : tag `2.19` du 2022-10-07 (date de commit), dernier tag du clone. `NEWS.md:2 @ origin/master` : `## 2.20 - unreleased`. OK.
- PHP 8.4 et recherche, #1516 : issue « Search does not work on php 8.4 », fermée le 2025-02-22, corrigée par `f0e5f7b search: Fix on PHP 8.4` (2025-02-22), aucun tag ne le contient (`git tag --contains` vide), donc master seulement. OK.
- 2.20 demande PHP 8.2+ : `NEWS.md:4 @ origin/master` : `**This version currently requires PHP 8.2 or newer.**` et `composer.json:6` : `"php": ">= 8.2.0"`. OK.
- Build `2.20-3f56000` : commit `3f56000` (2026-10-31) ancêtre de origin/master. URL `dl.cloudsmith.io/.../selfoss-2.20-3f56000.zip` : HTTP 200. L'archive contient `vendor/`, `public/client.*.js`, `config-example.ini`, `cliupdate.php`, `.nginx.conf`. OK (le « pas de `git clone` » est cohérent : le dépôt n'a ni `vendor/` ni client compilé).
- Mainteneur unique : sur 2026 `git log` donne 88 commits de Jan Tojnar, 42 dependabot, 6 Denperidge, 1 Nick Venenga, 1 Jonatan Nyberg. Correctifs réguliers, aucune release depuis 2022. OK.
- Spouts : youtube, reddit (`reddit2`), github, deviantart, tumblr présents dans `src/spouts/`. Twitter repose sur `TwitterV1ApiClient`. « plus accessible gratuitement » est un fait externe, non vérifiable dans le code (source missing, non bloquant).
- `gd` requis : `composer.json:7` `"ext-gd": "*"`; `requirements.md:9` : `PHP 8.2.0 or higher with the`php-gd` and `php-http`extensions enabled`. OK.
- `config.ini` facultatif, `config-example.ini` fourni, `defaults.ini` abandonné en 2.19 : `NEWS.md:173` : ``- `defaults.ini` file is no longer used, it is only provided for convenience under a new name `config-example.ini` ``. OK.
- Défauts : `dbType = 'sqlite'`, `itemsPerpage = 50`, `autoMarkAsRead = false`, `loadImagesOnMobile = false` (`Configuration.php:45,67,93,115`). OK.
- `load_images_on_mobile` : `Item.tsx:340` `!selfoss.isMobile() || configuration.loadImagesOnMobile` (lazy loading sur mobile). Doc : `Set to`1`to allow image lazy loading on mobile devices.` Formulation de l'article cohérente. OK.
- `salt` déprécié : `options.md:119` : `Not used for passwords generated using selfoss 2.19 or newer.` OK.
- Hash du mot de passe via `/password` : route `/password` dans `index.php:157`; `options.md:113` confirme. « obligatoirement » est une exagération mineure (le doc dit « can generate ») mais le champ attend bien un hash. OK.
- `base_url` : `options.md:101` : `use this option if you use a ssl proxy which changes the`$_SERVER`globals, most notably the URL path in which the app is installed.` OK.
- Triggers MySQL créés au premier lancement : `src/daos/mysql/Database.php:67,74` (`CREATE TRIGGER insert_updatetime_trigger`...). OK.
- `cliupdate.php` en cron : `README.md:26` : `You can also execute the`cliupdate.php`from command line.` Le script fait `chdir(__DIR__)`. OK.
- Debian 13 livre PHP 8.4 : fait externe connu, non revérifié localement.

## Tests

- `git fetch` puis lecture de `origin/master` (daa16d97f0f0391fa8c7d2b08832005ac13535c0) dans `~/Documents/work/src/selfoss` : code, NEWS, docs.
- Téléchargement de `selfoss-2.20-3f56000.zip` (HTTP 200), extraction en scratchpad : présence de `config-example.ini` (db_type=sqlite, items_perpage=50, auto_mark_as_read=0, load_images_on_mobile=0), `.nginx.conf`, `cliupdate.php`.
- nginx:alpine avec le bloc `server` de l'article (arbre `data/favicons/a.png`, `public/bg.gif`) : 404 et 404. Même arbre avec la regex upstream : 200 et 200. Confirme l'ERROR.
- Non exécuté : cron, MySQL réel, PHP-FPM.

Tally: claims=24 ERROR=1 OUTDATED=0 IMPRECISE=2
