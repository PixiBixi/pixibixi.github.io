---
article: docs/web/haproxy/operations.md
checked: '2026-12-20'
commit: f856d53d3b91358242c3d47d510a74d7dae70aae
sources:
- repo: haproxy
  path: doc/management.txt
  lines: 1572-1620, 1744-1766, 1796-1830, 2140-2165, 2278-2290, 2358-2368, 2538-2542,
    2677-2684, 2919-2925, 3041-3050, 3577-3582, 4347-4355, 4561-4600
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: doc/configuration.txt
  lines: 3712-3725, 10471-10520, 17232-17241, 17805-17825
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: src/stream.c
  lines: 1324-1350
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: src/server.c
  lines: '3617'
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: haproxy
  path: admin/systemd/haproxy.service.in
  lines: 10-11
  ref: v3.4.0
  commit: 64a335366dc1bb5431e28a75e3a22e4226ac9b8f
- repo: hatop
  path: bin/hatop
  lines: 1870-1884, 2016-2079
  ref: origin/HEAD
  commit: 2fb64ba464a40d53ec6b9cebfc59040f62dd9abe
- repo: haproxy
  path: doc/management.txt
  lines: 2638-2658 (purge), 3090 (unpublish backend), 4829-4850 (wait be-removable,
    be-unknown)
  ref: v3.5.0
  commit: cf7df90c5e5f6e0629cfe1626be938c5739a8385
unpinned: 4
---

# docs/web/haproxy/operations.md

Date de l'article : créé le 2026-08-02, dernière révision de contenu le 2026-11-01 (commit 7cf0c35c). Version de référence : HAProxy 3.4 (v3.4.0, image Docker `haproxy:3.4` = 3.4.7). `v3.4.0` est le dernier tag stable ; master est en 3.5-dev.

Non sourcés (unpinned) : `True-Client-IP` chez Akamai et `Fastly-Client-IP` chez Fastly (aucun clone local de ces produits).

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR | docs/web/haproxy/operations.md:79 | `socat -t60 /run/haproxy/admin.sock - <<< "` suivi de 3 commandes sur 3 lignes (`set server ... maint`, `shutdown sessions server`, `wait 30s srv-removable`) | Le socket est en mode non interactif par défaut : une seule ligne est lue, puis la connexion se ferme. Avec le heredoc de l'article, la 1re ligne est vide, donc rien ne s'exécute et socat n'imprime rien (testé sur 3.4.7). Même sans ligne vide, seule la 1re commande passe. Il faut séparer par `;` (`socat -t60 SOCK - <<< "set server b/s state maint; shutdown sessions server b/s; wait 30s srv-removable b/s"`) ou ouvrir par `prompt i`. `doc/management.txt:1579-1583 @ v3.4.0` : "In this mode, a single line may be sent. It is processed as a whole, responses are sent back, and the connection closes after the end of the response." et "they need to be delimited by a semi-colon (';')". |
| ERROR | docs/web/haproxy/operations.md:104 | Heredoc multi-lignes `experimental-mode on` / `add backend ...` / `add server ...` / `enable health ...` / `enable server ...` / `publish backend ...` | Même problème : sortie vide, aucun backend créé (testé). Avec `;` entre les commandes, `add backend`, `add server`, `enable health`, `enable server` et `publish backend` s'exécutent bien (testé sur 3.4.7, réponses "New backend registered.", "New server registered.", "Backend published."). Source : `doc/management.txt:1583 @ v3.4.0` : "they need to be delimited by a semi-colon (';')". |
| OUTDATED | docs/web/haproxy/operations.md:101 | "La fonctionnalité est encore expérimentale, d'où le `experimental-mode on` en tête de session." | Le statut expérimental a été retiré avant la 3.4.0 (commit du 2026-05-19, présent depuis v3.4-dev13) : `add backend` et `del backend` passent sans `experimental-mode on` sur 3.4.7 (testé, chaque appel socat est une session neuve). `git show 11bad0176` : "So we can drop the experimental status." La doc livrée avec v3.4.0 garde par erreur `[ EXPERIMENTAL ]` (`doc/management.txt:1744 @ v3.4.0`), mais `origin/master` l'a retirée (`doc/management.txt:1795 @ c2852d5b7`). La ligne `experimental-mode on` est inoffensive, l'affirmation "encore expérimentale" est fausse. |
| IMPRECISE | docs/web/haproxy/operations.md:116 | "`unpublish backend`, puis les serveurs comme dans la section précédente, puis `wait 30s be-removable be_new` et `del backend be_new`" | La section précédente ne supprime jamais les serveurs (maint, shutdown sessions, wait srv-removable), il manque `del server be_new/web1`. Testé : sans lui `del backend` répond "Only a backend without server can be deleted." et `wait be-removable` répond "Failed. Only a backend without server can be deleted.". `doc/management.txt:2144-2146 @ v3.4.0` : "all of its servers must first be removed (via "del server" CLI)". |
| IMPRECISE | docs/web/haproxy/operations.md:50 | `drain` ... dit la doc, *still allows it to accept new persistent connections* | Citation tronquée : le texte réel est "Setting the mode to "drain" only removes the server from load balancing but still allows it to be checked and to accept new persistent connections." (`doc/management.txt:2681-2684 @ v3.4.0`). Le sens est conservé, mais les guillemets italiques donnent une citation non verbatim. Le reste de la phrase (cookie de persistance, stick-table, `use-server`) est correct : `src/stream.c:1343 @ v3.4.0` `if ((srv->cur_state != SRV_ST_STOPPED) \|\| (px->options & PR_O_PERSIST) \|\| (s->flags & SF_FORCE_PRST))`, un serveur en drain n'est pas STOPPED. |
| IMPRECISE | docs/web/haproxy/operations.md:51 | "`maint` coupe le trafic entrant et les health checks" | Vrai sauf avec `option persist` ou `force-persist` : le même test `src/stream.c:1343 @ v3.4.0` laisse passer le trafic `use-server` vers un serveur STOPPED (maint) dans ce cas. Condition non dite, cas rare. |
| IMPRECISE | docs/web/haproxy/operations.md:19 | "Toutes les commandes de mutation de cet article, `set server ... state`, `disable health`, `set weight`, exigent `admin`." | Vrai pour les 3 citées (testé : `set weight` refusé au niveau par défaut `operator`), faux pour "toutes" : `clear table`, `publish backend`, `unpublish backend` sont accessibles en `operator`. `doc/management.txt:2540-2541 @ v3.4.0` : "This command is restricted and can only be issued on sockets configured for levels "operator" or "admin"." (publish backend). `add backend`, `del backend`, `enable/disable health` exigent bien `admin`. |
| IMPRECISE | docs/web/haproxy/operations.md:68 | "Ces commandes se tapent aussi directement dans HAtop." | HATop n'a pas de saisie de commande, il expose des touches (F1/F9 enable, F2/F10 disable, F3/F11 drain, F4 et autres pour le poids) qui émettent `set server %s/%s state drain`, `enable server`, `disable server`, `set weight`. Aucune touche n'émet `disable health` / `enable health` (aucune occurrence dans `bin/hatop`). `bin/hatop:2016-2018 @ 2fb64ba4` : `cliname = 'enable server'` / `cliname = 'disable server'`. |
| IMPRECISE | docs/web/haproxy/operations.md:177 | `http-request del-header X-Forwarded-For if !from_cf` après `http-request set-src req.hdr(CF-Connecting-IP) if from_cf` | L'ACL `from_cf` est réévaluée après `set-src`, sur l'IP déjà réécrite (l'IP du visiteur, absente de la liste Cloudflare), donc `!from_cf` est vrai pour le trafic Cloudflare légitime aussi. Testé sur 3.4.7 avec un écho de `req.hdrs` : src dans la liste, `CF-Connecting-IP: 1.2.3.4` + `X-Forwarded-For: 5.5.5.5` entrant, le backend reçoit un seul `x-forwarded-for: 1.2.3.4` (le `5.5.5.5` est supprimé). Résultat sûr, mais pas pour la raison que la config laisse croire. Ordre à inverser si on veut conserver le XFF de Cloudflare. |
| IMPRECISE | docs/web/haproxy/operations.md:201 | `install -m 0644 "$TMP" "$LST"` puis `haproxy -c ...` : "Le `haproxy -c` avant le reload attrape ce qui aurait échappé au reste." | Le check passe après l'`install` : une liste invalide reste en place (le `set -e` stoppe avant le reload, mais le fichier est déjà remplacé et le prochain run voit `cmp` identique et ne retente rien). Le prochain reload ou restart manuel échoue. Testé : une liste avec les 2 fichiers collés fait échouer `haproxy -c` avec `'131.0.72.0/222400:cb00::/32' is not a valid IPv4 or IPv6 address`. Il faut valider avant de remplacer (ou garder une copie de l'ancien fichier). |
| IMPRECISE | docs/web/haproxy/operations.md:209 | "`mv` ... laisse une ACL illisible par le process" | HAProxy lit ses fichiers d'ACL au parsing de la config, en root, avant de lâcher les privilèges (`user haproxy` ne s'applique qu'après). Un `0600 root:root` est donc lisible dans l'installation standard (unit `-Ws` lancé par root, `admin/systemd/haproxy.service.in:10 @ v3.4.0`). Le mode 0644 ne devient nécessaire que si HAProxy démarre sans root (`User=` dans l'unit). Le reste (mktemp en 0600, mv conserve le mode, traversée de filesystem) est correct. |
| IMPRECISE | docs/web/haproxy/operations.md:214 | "`True-Client-IP` chez Akamai, `Fastly-Client-IP` chez Fastly" | Source missing : non validé. Chez Akamai le header `True-Client-IP` n'est ajouté que si le comportement est activé dans la property (nom configurable), il n'existe pas par défaut. Le nom `Fastly-Client-IP` n'a pas pu être vérifié depuis une source locale. |

## Vérifié, sans écart

- Socket : 3 niveaux, `operator` par défaut, `user` refuse `show sess` et `show errors` (testé : "Permission denied" sur un socket `level user`, `show stat` passe ; un socket sans `level` autorise `show sess` et refuse `set weight`). `doc/configuration.txt:17812-17815 @ v3.4.0` : `"operator" is the default level and fits most common uses.`
- `expose-fd listeners` inutile en master-worker : `doc/management.txt:536 @ v3.4.0` "In master-worker mode, it does not need "expose-fd listeners"" (casse du I seule différente) ; les units distribués lancent `-Ws` (`admin/systemd/haproxy.service.in:10`).
- `show stat` colonnes `1-2,5-10,34-36` : scur, smax, slim, stot, bin, bout, rate, rate_lim, rate_max (numérotation CSV 1-based, la doc numérote en 0-based).
- `wait` : unité par défaut la milliseconde, `srv-removable` = en maintenance et sans connexion active ni idle, socat doit étendre `-t` : `doc/management.txt:4590-4601 @ v3.4.0` "The default unit for the delay is milliseconds" et "When used with the 'socat' utility, do not forget to extend socat's close timeout". Le flux avec `;` fonctionne (testé).
- `add server` crée le serveur en maintenance (`src/server.c:3617 @ v3.4.0` `srv->next_admin = SRV_ADMF_FMAINT;`, testé : état MAINT) et le health check est désactivé (`doc/management.txt:1818-1820` "the health-check is disabled by default and must be enabled independently from the server using the "enable health" command"). Les 2 `enable` sont nécessaires.
- `add backend` nouveau en 3.4 : absent de `doc/management.txt @ v3.3.0`, présent en 3.4.0 ; backend né non publié (`doc/management.txt:1752-1754`). `del backend` refuse un backend cité par `use_backend` ou portant une stick-table (`doc/management.txt:2147-2153`).
- `option forwardfor` ajoute une occurrence à la fin (`doc/configuration.txt:10490-10494 @ v3.4.0` "this header is always appended at the end of the existing header list, the server must be configured to always use the last occurrence"), testé : `x-forwarded-for: 5.5.5.5` puis `x-forwarded-for: 127.0.0.1`.
- Fichiers Cloudflare `ips-v4` / `ips-v6` sans saut de ligne final (testé : dernier octet `2`), concaténation collée refusée par `haproxy -c` (testé), avec les `echo` la config est valide.
- `allow-0rtt` : `doc/configuration.txt:17233-17236 @ v3.4.0` "Because it is vulnerable to replay attacks, you should only allow if for requests that are safe to replay, i.e. requests that are idempotent." (la doc mentionne aussi `wait-for-handshake` pour les requêtes non sûres, l'article est plus strict, sans conséquence).
- Fraîcheur depuis le 2026-08-02 : seul `v3.4.0` est sorti dans la branche 3.4. 3.5-dev ajoute `wait -u` (mode non interruptible) et retire "experimental" de la doc `add backend`, rien qui contredise l'article hors le point OUTDATED ci-dessus.

## Tests

- `docker run --rm haproxy:3.4` (3.4.7) avec sockets `level admin`, par défaut et `level user` : `show sess`, `show errors`, `show stat`, `set weight` par niveau. Résultat : user refusé sur `show sess`/`show errors`, operator refuse `set weight`.
- Heredocs multi-lignes de l'article (maint/shutdown/wait et add backend) : variantes avec ligne vide initiale, sans, avec `prompt`, avec `;`. Résultat : seule la forme `;` (ou `prompt` en 1re ligne) exécute plusieurs commandes ; la forme de l'article n'affiche rien.
- Cycle de vie complet d'un backend dynamique (`add backend`, `add server`, `enable health`, `enable server`, `publish backend`, `unpublish backend`, `set server state maint`, `shutdown sessions server`, `wait srv-removable`, `wait be-removable`, `del backend`, `del server`) avec `;`. Résultat : `del backend` échoue tant que le serveur n'est pas supprimé ; `add backend`/`del backend` passent sans `experimental-mode on`.
- `haproxy -c` avec la liste Cloudflare récupérée en direct (`curl https://www.cloudflare.com/ips-v4` et `ips-v6`), avec et sans les `echo`. Résultat : sans `echo`, `'131.0.72.0/222400:cb00::/32' is not a valid IPv4 or IPv6 address`.
- Config Cloudflare de l'article (sans TLS, port 8443) avec un backend écho `%[req.hdrs]`, source hors liste puis dans la liste (127.0.0.1/32 ajouté). Résultat : hors liste, XFF = IP source ; dans la liste, XFF = `CF-Connecting-IP`, le XFF entrant est supprimé.
- `option forwardfor` seul avec XFF entrant forgé : deux occurrences, la nôtre en dernier.
- Script cron : non exécuté en entier (pas de systemd dans le conteneur) ; ses étapes ont été testées séparément (mode du fichier, `haproxy -c`, concaténation).

Tally: claims=42 ERROR=2 OUTDATED=1 IMPRECISE=9

## Passe 2026-12-20 : ajouts HAProxy 3.5 (commit f23befb3)

Seules les lignes ajoutées par `f23befb3` ont été vérifiées, contre `v3.5.0`.

| Severity | Line | Article | Actual |
|---|---|---|---|
| ERROR (régression, corrigé) | docs/web/haproxy/operations.md:97 | "En 3.4 la commande est encore expérimentale et la ligne commence par `experimental-mode on;`, elle n'en a plus besoin en 3.5." | Réintroduit l'OUTDATED de la passe 2026-11-29 (l.101 à l'époque). Le statut expérimental a été retiré avant la 3.4.0 : `git show 11bad0176` ("MINOR: proxy: remove the experimental status on dynamic backends", 2026-05-19), présent dans `v3.4-dev13` et `v3.4.0`. Seule la doc livrée avec la 3.4.0 garde par erreur `[ EXPERIMENTAL ]` (`doc/management.txt:1744 @ v3.4.0`), corrigée dans `doc/management.txt:1795 @ v3.5.0`. Le test de la passe précédente (3.4.7, `add backend` sans `experimental-mode on`) reste valable. |

### Vérifié, sans écart

- `purge all servers` met les serveurs en maintenance et les supprime une fois vides, `purge backend` supprime le backend en arrière-plan (l.107-110) : `doc/management.txt:2638-2658 @ v3.5.0`. `purge backend` exige que tous les serveurs soient déjà retirés ou marqués, d'où l'ordre `unpublish`, `purge all servers`, `purge backend` de l'exemple.
- `wait 30s be-unknown be_new` (l.113) : `doc/management.txt:4829-4850 @ v3.5.0`.

Tally (passe 2026-12-20) : claims=3 ERROR=1 OUTDATED=0 IMPRECISE=0
