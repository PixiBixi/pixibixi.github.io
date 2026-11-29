---
article: docs/web/varnish/config.md
checked: '2026-11-29'
commit: 018d2c29725ba411aa903a2b3e10faf5d3c2e07d
sources:
- repo: vinyl-cache
  path: bin/vinyld/builtin.vcl
  lines: 28-330
  ref: origin/9.0
  commit: cec6422011289b933ead50defaf09f60c75a3960
- repo: vinyl-cache
  path: bin/vinyld/cache/cache_req_fsm.c
  lines: 170-185, 900-920
  ref: origin/9.0
  commit: cec6422011289b933ead50defaf09f60c75a3960
- repo: vinyl-cache
  path: bin/vinyld/cache/cache_vary.c
  lines: 195-225
  ref: origin/9.0
  commit: cec6422011289b933ead50defaf09f60c75a3960
- repo: vinyl-cache
  path: include/tbl/params.h
  lines: 589-597
  ref: origin/9.0
  commit: cec6422011289b933ead50defaf09f60c75a3960
- repo: vinyl-cache
  path: doc/changes.rst
  lines: 99-180
  ref: origin/9.0
  commit: cec6422011289b933ead50defaf09f60c75a3960
- repo: vinyl-cache
  path: doc/changes.rst
  lines: 1-95
  ref: origin/9.1
  commit: 7474bc4a17a6928c09e68edab53c315b9513b06d
- repo: varnish-cache
  path: bin/varnishd/builtin.vcl
  lines: 55-95, 255-265
  ref: origin/8.0
  commit: 855a97d6ecf60293bebcc1d2dbce1e9510573bba
unpinned: 3
---

# docs/web/varnish/config.md

Article date: 2026-02-21 (premier commit). Les VCL compilent et se comportent comme décrit, sauf la purge (1 ERROR) et quelques formulations trop larges.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/web/varnish/config.md:99-112 | `acl purge` + `return (purge)` avec `call detect_device;` en tête de `vcl_recv`, test `curl -X PURGE -H 'Host: blog.example.com' http://127.0.0.1/mon-article/` | La requête PURGE passe par `detect_device` puis `vcl_hash` : sans User-Agent mobile, `X-Device = "desktop"`, donc le hash n'inclut pas `X-Device` et seule la variante desktop est purgée. Les variantes `smart` et `other` restent servies. Testé (varnishtest, Varnish 8.0.2) : après `PURGE /a`, desktop = MISS, mobile (`User-Agent: iPhone`) = HIT. Le PURGE doit forcer le hash (par exemple purger chaque variante, ou ne pas faire dépendre le hash de `X-Device` pour `PURGE`). `bin/vinyld/builtin.vcl` @ origin/9.0 : `sub vcl_builtin_hash { hash_data(req.url);` (le hash utilisateur de l'article ajoute `X-Device` avant) |
| IMPRECISE | docs/web/varnish/config.md:29 | "Les fichiers statiques ... restent 5 jours en cache" | Faux si le backend envoie `Cache-Control: private/no-cache/no-store` sur le statique : `set beresp.ttl = 5d` passe, puis le builtin rend l'objet uncacheable. Testé (Varnish 8.0.2) : `/s.css` avec `Cache-Control: private` est refetché à chaque requête. `builtin.vcl` @ origin/9.0 : `beresp.http.Cache-Control ~ "(?i:no-cache\|no-store\|private)")) { call vcl_beresp_hitmiss;`. Le `ttl = 5d` écrase aussi un `max-age` plus court du backend |
| IMPRECISE | docs/web/varnish/config.md:50-53 | "Laravel session-monster sets X-No-Session when the session cookie is not needed" (testé dans `vcl_recv` sur `req.http.X-No-Session`) | Source missing (gist d'origine non vérifié). Comme le test porte sur un en-tête de requête, n'importe quel client peut envoyer `X-No-Session: yeah` et faire retirer son `Cookie` : testé, la requête avec cookie + ce header est mise en cache (cache_hit sur la suivante). L'en-tête est normalement posé par l'app en réponse, pas par le client. À commenter ou à restreindre |
| IMPRECISE | docs/web/varnish/config.md:20 | "`vcl_recv` : `pass` sur tout ce qui n'est pas GET/HEAD" | Seuls PUT, POST, TRACE, OPTIONS, DELETE et PATCH passent. Les autres méthodes (dont `PURGE`, `CONNECT`) reçoivent un 501 : `builtin.vcl` @ origin/8.0:75-79 `if (req.method != "GET" && req.method != "HEAD") { # We only deal with GET and HEAD by default. return (pass);` précédé de `set req.http.Connection = "close"; return (synth(501));`. L'article le dit correctement plus bas (ligne 188) |
| IMPRECISE | docs/web/varnish/config.md:88 | "pas de cache sur l'admin, le login, les flux et les uploads" | La regex `(media-upload\|async-upload\|file\|xmlrpc)\.php` ne vise que les scripts d'upload (`media-upload.php`, `async-upload.php`), pas `/wp-content/uploads/`. Testé : `/wp-content/uploads/2026/a.jpg` et `a.pdf` sont cachés (HIT). `file\.php` matche aussi tout `*file.php`, et `/feed` matche `/feedback` (testé : jamais caché) |
| IMPRECISE | docs/web/varnish/config.md:16 | "le service s'appelle `vinyl-cache`" ; "Le nom Varnish reste à une distribution aval de Varnish Software" | Source missing : le clone ne contient pas le packaging (unit systemd) ni de texte sur la distribution aval. Confirmés dans `doc/changes.rst` @ origin/9.0 : `varnishd` -> `vinyld`, `varnishlog` -> `vinyllog`, `varnishstat` -> `vinylstat`, `etc/varnish` -> `etc/vinyl-cache` (`/etc/vinyl-cache`), `The X-Varnish header is now X-Vinyl`, 9.0.0 daté 2026-03-16 |
| IMPRECISE | docs/web/varnish/config.md:201 | `vinyld -C -f ... > /dev/null && systemctl reload vinyl-cache` | `varnishd -C` imprime la VCL C sur stdout et les erreurs sur stderr, la redirection est correcte (testé 8.0 : rc=0, erreurs visibles). Le nom du service `vinyl-cache` n'est pas vérifiable dans le code source (voir ligne ci-dessus). Pas d'`vinyld` testé : aucune image Vinyl Cache disponible localement |

## Claims vérifiés sans écart

- `http_gzip_support` actif par défaut : `include/tbl/params.h:593` `/* def */ "on",` @ origin/9.0
- Une seule variante gzip, décompression à la volée, pas de `Vary` sur `Accept-Encoding` : `cache_vary.c` "we do not vary on Accept-Encoding, because we want everybody to get the gzipped object, and vinyl will gunzip as necessary"
- `deflate` non géré : aucune gestion de `deflate` côté `Accept-Encoding` dans `bin/vinyld/cache` (seulement zlib interne)
- Varnish ajoute `client.ip` à `X-Forwarded-For` : `cache_req_fsm.c:914` `http_AppendHeader(req->http, H_X_Forwarded_For, ci);`
- Le builtin `vcl_backend_response` refuse `Set-Cookie`, `Cache-Control: private/no-store/no-cache`, TTL <= 0, `Vary: *` (`vcl_beresp_cookie`, `vcl_beresp_control`, `vcl_beresp_stale`, `vcl_beresp_vary`), et enchaîne après le code utilisateur
- Le builtin `vcl_recv` passe sur `Authorization` et `Cookie` ; le hash builtin ajoute URL + Host
- Sans bloc PURGE, 501 sur `PURGE` (méthode absente de la liste du builtin)
- `Via` ajouté par Varnish (`cache_req_fsm.c:914` `http_AppendHeader(req->http, H_Via, ...)`) ; `X-Vinyl` posé à la place de `X-Varnish` en 9.0
- 9.1.0 (2026-09-16) : un seul correctif VCL (`.upper()`/`.lower()`, VSV00020), aucun impact sur les 2 VCL

## Tests

- Extraction des 2 blocs `vcl` de l'article dans le scratchpad.
- `varnishd -C -f` des 2 VCL sur les images Docker `varnish:8.0` (8.0.2), `varnish:9.0.3` et `varnish:9.1` : rc=0 pour les 6 compilations. Ce sont des binaires `varnishd`, pas `vinyld` (pas d'image Vinyl Cache locale).
- varnishtest sur `varnish:8.0` avec la VCL WordPress : cookies de tracking (`_ga`, `_gid`) retirés et page cachée (HIT) ; `wordpress_logged_in_` passe (MISS permanent) ; `/wp-content/uploads/*.jpg|pdf` cachés ; `/feedback` jamais caché ; variantes desktop/mobile séparées ; PURGE desktop ne purge pas la variante mobile (échec confirmé, ERROR ci-dessus).
- varnishtest sur la VCL générique : `Cache-Control: private` sur un `.css` n'est pas caché malgré `ttl = 5d` ; `Cache-Control` navigateur `public, max-age=604800` posé en `vcl_deliver` ; `X-No-Session` forgé par un client retire le `Cookie` et la réponse est cachée.
- Non testé : service `vinyl-cache` et `vinyld` réels, gists d'origine (hors clones locaux).

Tally: claims=24 ERROR=1 OUTDATED=0 IMPRECISE=6
