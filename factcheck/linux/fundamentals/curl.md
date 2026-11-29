---
article: docs/linux/fundamentals/curl.md
checked: '2026-11-29'
commit: 5c0aee697fb10af4f437444010a72884a2a5fb5d
sources:
- repo: curl
  path: docs/cmdline-opts/connect-to.md
  lines: 1-45
  ref: origin/master
  commit: fccb17ebfabc46addc652c458993b54c3bf64a75
- repo: curl
  path: docs/cmdline-opts/resolve.md
  lines: 14-50
  ref: origin/master
  commit: fccb17ebfabc46addc652c458993b54c3bf64a75
- repo: curl
  path: docs/cmdline-opts/write-out.md
  lines: 103-124, 240-275
  ref: origin/master
  commit: fccb17ebfabc46addc652c458993b54c3bf64a75
- repo: curl
  path: docs/cmdline-opts/trace-time.md
  lines: 1-14
  ref: origin/master
  commit: fccb17ebfabc46addc652c458993b54c3bf64a75
unpinned: 1
---

# docs/linux/fundamentals/curl.md

Article daté de 2021 (sortie de cert du 21 mars 2021). Version curl testée en local : 8.22.0.

| Severity | Line | Article | Actual |
|---|---|---|---|
| OUTDATED | docs/linux/fundamentals/curl.md:97 | sortie `Server certificate` avec `subject: CN=*.jdelgado.fr`, `issuer: ... CN=R3`, `Using HTTP2, server supports multi-use`, `Copying HTTP/2 data in stream buffer...`, `SSL certificate verify ok.`, dates 2021 | La sortie réelle de curl 8.22.0 sur ce même host est différente : `*   subject: CN=wiki.jdelgado.fr`, `*   issuer: C=US; O=Let's Encrypt; CN=YR1`, `*   subjectAltName: "wiki.jdelgado.fr" matches cert's "wiki.jdelgado.fr"`, `* SSL certificate verified via OpenSSL.`, plus des lignes `Certificate level N`, `[HTTP/2] [1] ...`. Les lignes `Using HTTP2...`, `Copying HTTP/2 data...`, `Using Stream ID`, `easy handle` n'existent plus. Le certificat montré est expiré depuis 2021. Run local : `curl -vI https://wiki.jdelgado.fr 2>&1 \| awk ...` |
| IMPRECISE | docs/linux/fundamentals/curl.md:41 | `time_namelookup:  0,015000` (virgule décimale) | curl affiche toujours un point, même avec `LC_ALL=fr_FR.UTF-8` : run local donne `time_namelookup:  0.058937`. Les virgules ne peuvent pas venir de curl. Source : `src/tool_writeout.c:477` (valeurs `CURLINFO_*_TIME_T` formatées en entier.micro) |
| IMPRECISE | docs/linux/fundamentals/curl.md:55 | `curl --write-out %{json}` "en JSON" | Variable non datée : `docs/cmdline-opts/write-out.md:124` "A JSON object with all available keys except `header_json`. (Added in 7.70.0)". À dater (curl >= 7.70.0). Sans `-s` le progress meter pollue aussi stderr (observé au run). |
| IMPRECISE | docs/linux/fundamentals/curl.md:83 | "`--connect-to` fait la même chose mais s'applique à tous les ports d'un coup" | Pas la même chose : `--resolve` donne une IP, `--connect-to` redirige vers un autre hostname (résolu par DNS) ; le "tous les ports" vient d'un `PORT1` vide. `docs/cmdline-opts/connect-to.md` : "`HOST1` and `PORT1` may be empty strings, meaning any host or any port number." et "This option is only used to establish the network connection. It does NOT affect the hostname/port number that is used for TLS/SSL (e.g. SNI, certificate verification) or for the application protocols." |

Claims vérifiés sans écart : `--trace-time` existe (`Added: 7.14.0`), noms des variables `time_namelookup/connect/appconnect/pretransfer/redirect/starttransfer/total` (run local OK), `--resolve host:port:ip` garde Host/SNI/validation TLS (`resolve.md` : "Provide a custom address for a specific host and port pair"), plusieurs `--resolve` cumulables (`Multi: append` côté connect-to, resolve idem), `--connect-to example.com::staging.internal:` conforme à la syntaxe, lien `curl.se/docs/manpage.html#-w` valide (ancre `name="-w"` présente), `-o saved` avec `%{json}` fonctionne.

## Tests

- `curl -w "@f.txt" -o /dev/null -s https://wiki.jdelgado.fr` avec `LC_ALL=fr_FR.UTF-8` : sortie avec points décimaux, mêmes 7 champs.
- `curl --write-out %{json} https://google.com -o saved` : JSON valide imprimé, progress meter sur stderr.
- `curl -vI https://wiki.jdelgado.fr 2>&1 | awk '/^\* Server certificate:/ ...'` : fonctionne, sortie différente de l'article (voir OUTDATED).
- Pas de test `--resolve`/`--connect-to` en conteneur (comportement lu dans la doc source).
- Freshness : tag courant du clone `rc-8_24_0-2`, curl local 8.22.0 ; rien d'autre ne touche les claims.

Tally: claims=12 ERROR=0 OUTDATED=1 IMPRECISE=3
